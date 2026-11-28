export function collectSurface(options = {}) {
  if (!options || typeof options !== 'object' || Array.isArray(options)) {
    throw new Error('Expected an options object');
  }
  const { root = 'body', state = 'unspecified', maxElements = 5000 } = options;
  if (typeof root !== 'string' || !root.trim() || typeof state !== 'string' || !state.trim()) {
    throw new Error('root and state must be nonempty strings');
  }
  if (!Number.isInteger(maxElements) || maxElements < 1 || maxElements > 20000) {
    throw new Error('maxElements must be an integer from 1 to 20000');
  }
  const roots = document.querySelectorAll(root);
  if (roots.length !== 1) throw new Error(`root must match exactly one element; matched ${roots.length}`);
  const scope = roots[0];
  const doc = document.documentElement;
  const observations = [];
  const omissions = [];
  const round = value => Math.round(value * 100) / 100;
  const box = node => {
    const b = node.getBoundingClientRect();
    return Object.fromEntries(['left', 'top', 'right', 'bottom', 'width', 'height'].map(key => [key, round(b[key])]));
  };
  const styles = new WeakMap();
  const style = node => {
    if (!styles.has(node)) styles.set(node, getComputedStyle(node));
    return styles.get(node);
  };
  const locator = node => {
    if (node.id && document.querySelectorAll(`#${CSS.escape(node.id)}`).length === 1) {
      return `#${CSS.escape(node.id)}`;
    }
    const parts = [];
    for (let n = node; n; n = n.parentElement) {
      const tag = n.localName;
      const siblings = n.parentElement ? [...n.parentElement.children].filter(s => s.localName === tag) : [n];
      parts.unshift(`${tag}:nth-of-type(${siblings.indexOf(n) + 1})`);
    }
    return parts.join(' > ');
  };
  const clips = value => ['hidden', 'clip', 'auto', 'scroll'].includes(value);
  const isRendered = node => {
    const b = node.getBoundingClientRect();
    if (!node.getClientRects().length || b.width <= 0 || b.height <= 0) return false;
    if (['hidden', 'collapse'].includes(style(node).visibility)) return false;
    let left = b.left, right = b.right, top = b.top, bottom = b.bottom;
    for (let n = node; n; n = n.parentElement) {
      const s = style(n);
      if (s.display === 'none' || Number(s.opacity) === 0 || s.contentVisibility === 'hidden') return false;
      if (n !== node && n !== document.body && n !== doc) {
        const bounds = n.getBoundingClientRect();
        if (clips(s.overflowX)) { left = Math.max(left, bounds.left); right = Math.min(right, bounds.right); }
        if (clips(s.overflowY)) { top = Math.max(top, bounds.top); bottom = Math.min(bottom, bounds.bottom); }
      }
    }
    return right > left && bottom > top;
  };
  const contextFor = node => {
    for (let n = node.parentElement; n && n !== doc && n !== document.body; n = n.parentElement) {
      const s = style(n);
      if (clips(s.overflowX)) return { selector: locator(n), bounds: box(n), overflowX: s.overflowX };
    }
    return null;
  };
  const isPositioned = node => {
    for (let n = node; n && n !== doc; n = n.parentElement) {
      const pos = style(n).position;
      if (pos === 'absolute' || pos === 'fixed' || pos === 'sticky') return true;
      if (n === scope) break;
    }
    return false;
  };
  const isAncestor = (anc, node) => {
    for (let p = node.parentElement; p; p = p.parentElement) {
      if (p === anc) return true;
    }
    return false;
  };
  const add = (kind, node, evidence) => observations.push({
    kind, disposition: 'needs-review', selector: locator(node), bounds: box(node), ...evidence
  });
  const nodes = [];
  const walker = document.createTreeWalker(scope, NodeFilter.SHOW_ELEMENT);
  let current = scope;
  while (current && nodes.length < maxElements) { nodes.push(current); current = walker.nextNode(); }
  if (current) omissions.push({ kind: 'element-limit', limit: maxElements, remaining: 'not-counted' });
  let skipped = 0;
  const parentsWithRenderedChild = new Set();
  const emptyCandidates = [];
  const collisionCandidates = [];
  const referencedFamilies = new Set();
  const collisionTags = new Set(['img', 'svg', 'button', 'a', 'input', 'select', 'textarea']);
  const regionTags = new Set(['main', 'section', 'article', 'figure', 'svg']);
  for (const node of nodes) {
    if (node.shadowRoot) omissions.push({ kind: 'shadow-root', selector: locator(node) });
    if (node.localName === 'iframe') omissions.push({ kind: 'frame-document', selector: locator(node) });
    if (!isRendered(node)) { skipped++; continue; }
    for (let p = node.parentElement; p && p !== doc; p = p.parentElement) {
      parentsWithRenderedChild.add(p);
      if (p === scope) break;
    }
    const s = style(node);
    const b = node.getBoundingClientRect();
    if (s.fontFamily) {
      for (const fam of String(s.fontFamily).split(',')) {
        const clean = fam.trim().replace(/^["']|["']$/g, '').toLowerCase();
        if (clean) referencedFamilies.add(clean);
      }
    }
    const excessX = node.scrollWidth - node.clientWidth;
    const excessY = node.scrollHeight - node.clientHeight;
    const directText = [...node.childNodes].some(child => child.nodeType === Node.TEXT_NODE && child.textContent.trim());
    const dimensions = {
      clientWidth: node.clientWidth, clientHeight: node.clientHeight,
      scrollWidth: node.scrollWidth, scrollHeight: node.scrollHeight,
      scrollLeft: round(node.scrollLeft), scrollTop: round(node.scrollTop),
      overflowX: s.overflowX, overflowY: s.overflowY, whiteSpace: s.whiteSpace,
      textOverflow: s.textOverflow, direction: s.direction
    };
    const scrollX = excessX > 1 && ['auto', 'scroll'].includes(s.overflowX);
    const scrollY = excessY > 1 && ['auto', 'scroll'].includes(s.overflowY);
    if (node.clientWidth > 0 && node.clientHeight > 0 && (scrollX || scrollY)) {
      add('scroll-container', node, { ...dimensions, axes: [scrollX && 'x', scrollY && 'y'].filter(Boolean) });
    }
    const clippedX = excessX > 1 && ['hidden', 'clip'].includes(s.overflowX);
    const clippedY = excessY > 1 && ['hidden', 'clip'].includes(s.overflowY);
    if (node.clientWidth > 0 && node.clientHeight > 0 && (clippedX || clippedY)) {
      add('clipped-content', node, { ...dimensions, contentKind: directText ? 'direct-text' : 'descendants-or-decoration',
        axes: [clippedX && 'x', clippedY && 'y'].filter(Boolean) });
    }
    if (node !== scope && node !== doc && (b.left < -1 || b.right > doc.clientWidth + 1)) {
      add('viewport-edge', node, { viewportWidth: doc.clientWidth, horizontalOwner: contextFor(node) });
    }
    if (node.matches('button,a[href],input:not([type="hidden"]),select,textarea,[role="button"],[role="link"],[role="checkbox"],[role="switch"]') &&
        !node.matches(':disabled,[aria-disabled="true"]') && !node.closest('[inert]') && (b.width < 24 || b.height < 24)) {
      add('small-target', node, { threshold: 24, note: 'Dimensions only; spacing, inline, equivalent and other exceptions need review' });
    }
    if (node.localName === 'img' && node.complete === true && typeof node.naturalWidth === 'number' && node.naturalWidth === 0) {
      add('broken-media', node, { naturalWidth: 0, naturalHeight: node.naturalHeight ?? 0 });
    }
    if (regionTags.has(node.localName) && b.width >= 120 && b.height >= 80) {
      emptyCandidates.push({ node, b, s, directText });
    }
    if (node !== scope && node !== doc && (directText || collisionTags.has(node.localName)) && !isPositioned(node)) {
      collisionCandidates.push({ node, rect: b });
    }
  }
  for (const cand of emptyCandidates) {
    const isEmptySvg = cand.node.localName === 'svg' && cand.node.children.length === 0 && !cand.directText;
    const isEmptyRegion = cand.node.localName !== 'svg' && !parentsWithRenderedChild.has(cand.node) && !cand.directText && (!cand.s.backgroundImage || cand.s.backgroundImage === 'none');
    if (isEmptySvg || isEmptyRegion) {
      add('empty-region', cand.node, { tag: cand.node.localName, area: round(cand.b.width * cand.b.height) });
    }
  }
  const COLLISION_NODE_CAP = 400;
  const COLLISION_OUT_CAP = 50;
  if (collisionCandidates.length > COLLISION_NODE_CAP) {
    omissions.push({ kind: 'collision-node-limit', limit: COLLISION_NODE_CAP, remaining: collisionCandidates.length - COLLISION_NODE_CAP });
  }
  const flowItems = collisionCandidates.slice(0, COLLISION_NODE_CAP).sort((a, b) => a.rect.top - b.rect.top);
  let collisionCount = 0;
  let collisionCapped = false;
  for (let i = 0; i < flowItems.length && !collisionCapped; i++) {
    const a = flowItems[i];
    for (let j = i + 1; j < flowItems.length; j++) {
      const bItem = flowItems[j];
      if (bItem.rect.top >= a.rect.bottom - 2) break;
      if (isAncestor(a.node, bItem.node) || isAncestor(bItem.node, a.node)) continue;
      const ow = Math.min(a.rect.right, bItem.rect.right) - Math.max(a.rect.left, bItem.rect.left);
      const oh = Math.min(a.rect.bottom, bItem.rect.bottom) - Math.max(a.rect.top, bItem.rect.top);
      if (ow <= 2 || oh <= 2) continue;
      const minArea = Math.min(a.rect.width * a.rect.height, bItem.rect.width * bItem.rect.height);
      const overlapPct = minArea > 0 ? (ow * oh) / minArea : 0;
      if (overlapPct < 0.1) continue;
      if (collisionCount >= COLLISION_OUT_CAP) {
        collisionCapped = true;
        omissions.push({ kind: 'collision-limit', limit: COLLISION_OUT_CAP });
        break;
      }
      collisionCount++;
      add('element-collision', a.node, { withSelector: locator(bItem.node), overlapArea: round(ow * oh), overlapPct: round(overlapPct * 100) });
    }
  }
  if (document.fonts && typeof document.fonts[Symbol.iterator] === 'function') {
    const seenFonts = new Set();
    for (const face of document.fonts) {
      const fam = String(face.family || '').trim().replace(/^["']|["']$/g, '').toLowerCase();
      if (face.status !== 'error' && !(face.status === 'unloaded' && fam && referencedFamilies.has(fam))) continue;
      const key = `${fam}|${face.weight || 'normal'}|${face.style || 'normal'}|${face.status}`;
      if (seenFonts.has(key)) continue;
      seenFonts.add(key);
      add('font-load-failure', scope, {
        family: String(face.family || ''), weight: String(face.weight || 'normal'),
        style: String(face.style || 'normal'), status: face.status
      });
    }
  }
  const viewport = window.visualViewport;
  return {
    schemaVersion: 1, state, capturedAt: new Date().toISOString(), root,
    coverage: {
      status: omissions.length ? 'partial' : 'complete-light-dom',
      inspected: nodes.length, rendered: nodes.length - skipped, skipped, omissions,
      limitations: ['Closed shadow roots cannot be detected', 'No paint-order occlusion, clip-path, mask, pseudo-element, accessibility, contrast or source mapping audit',
        'Observations need product and state review; zero observations is not acceptance']
    },
    environment: {
      userAgent: navigator.userAgent,
      width: innerWidth, height: innerHeight, clientWidth: doc.clientWidth, clientHeight: doc.clientHeight,
      scrollX: window.scrollX, scrollY: window.scrollY, devicePixelRatio: window.devicePixelRatio,
      colorScheme: matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light',
      reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
      visualViewport: viewport ? { width: viewport.width, height: viewport.height, offsetLeft: viewport.offsetLeft,
        offsetTop: viewport.offsetTop, scale: viewport.scale } : null
    },
    document: { scrollWidth: doc.scrollWidth, scrollHeight: doc.scrollHeight,
      horizontalOverflow: doc.scrollWidth > doc.clientWidth + 1 },
    observations
  };
}
