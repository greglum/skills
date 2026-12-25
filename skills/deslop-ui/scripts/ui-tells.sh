#!/usr/bin/env bash
set -euo pipefail
if [ $# -eq 0 ]; then echo "usage: ui-tells.sh PATH..." >&2; exit 2; fi
for dependency in grep find sed perl; do
  if ! command -v "$dependency" >/dev/null 2>&1; then
    printf 'ui-tells: missing dependency: %s\n' "$dependency" >&2
    exit 2
  fi
done
targets=()
for target in "$@"; do
  if [ ! -f "$target" ] && [ ! -d "$target" ]; then
    printf 'ui-tells: target is not a file or directory: %s\n' "$target" >&2
    exit 2
  fi
  case "$target" in /*) targets+=("$target") ;; *) targets+=("./$target") ;; esac
done
set -- "${targets[@]}"
INCLUDE=(--include='*.tsx' --include='*.jsx' --include='*.ts' --include='*.js' --include='*.vue' --include='*.svelte' --include='*.html' --include='*.css' --include='*.scss' --include='*.mdx')
EXCLUDE=(--exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=coverage --exclude-dir=.git --exclude='*.test.*' --exclude='*.spec.*' --exclude='*.stories.*')
strong=0
emit_hits() {
  local label="$1" strength="$2" hits="$3"
  [ -z "$hits" ] && return 0
  printf '\n== %s (%s) ==\n' "$label" "$strength"
  printf '%s\n' "$hits" | sed -n '1,200p;201{s/.*/[ui-tells: more matches omitted; narrow the target or inspect the source]/;p;}'
  [ "$strength" = strong ] && strong=1
  return 0
}
run() {
  local label="$1" pattern="$2" strength="$3"
  shift 3
  local hits status
  if hits=$(grep -rnHE "${INCLUDE[@]}" "${EXCLUDE[@]}" -- "$pattern" "$@"); then
    emit_hits "$label" "$strength" "$hits"
  else
    status=$?
    [ "$status" -eq 1 ] && return 0
    printf 'ui-tells: scan failed for %s\n' "$label" >&2
    return 2
  fi
}
find_sources() {
  find -H "$@" \
    \( -type d \( -name node_modules -o -name dist -o -name build -o -name coverage -o -name .git \) -prune \) -o \
    \( -type f \( -name '*.tsx' -o -name '*.jsx' -o -name '*.ts' -o -name '*.js' -o -name '*.vue' -o -name '*.svelte' -o -name '*.html' -o -name '*.css' -o -name '*.scss' -o -name '*.mdx' \) ! -name '*.test.*' ! -name '*.spec.*' ! -name '*.stories.*' -print0 \)
}
run_all() {
  run "V1 decorative gradient (purple/indigo/violet/fuchsia/pink families or via-)" \
      '(from|via|to)-(purple|indigo|violet|fuchsia|pink)-[0-9]{2,3}|bg-gradient-to-[a-z]{1,2}[^"'"'"'`]*(via-|from-(purple|indigo|violet|fuchsia|pink))' strong "$@"
  run "V2 gradient text fill" 'bg-clip-text|text-transparent' strong "$@"
  run "V3 glow / blob / aurora" 'blur-(2xl|3xl)|drop-shadow-\[|shadow-\[0_0_|mix-blend-(screen|plus-lighter)|animate-(aurora|glow|blob)' strong "$@"
  run "V4 glassmorphism" 'backdrop-blur|bg-white/[0-9]{1,2}\b.*border-white/|bg-black/[0-9]{1,2}\b.*border-white/' strong "$@"
  run "V6 uniform large radius" 'rounded-(2xl|3xl|\[[0-9]{2,}px\])' weak "$@"
  run "V7 heavy shadow on content" 'shadow-(xl|2xl)\b' weak "$@"
  # shellcheck disable=SC2016
  if emoji_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = "\n";
      my $ln = 0;
      while (my $line = <$fh>) {
        $ln++;
        print "$file:$ln:$line" if $line =~ /[\x{1F300}-\x{1FAFF}\x{2600}-\x{27BF}\x{2B50}\x{2705}]/;
      }
      close $fh;
    }
    exit $status;
  '); then
    emit_hits "V8 emoji in markup or strings" strong "$emoji_hits"
  else
    echo 'ui-tells: emoji scan failed' >&2
    return 2
  fi
  run "V9 sparkle / magic icons" 'Sparkles?Icon|WandIcon|Wand2|MagicWand|<Sparkle' strong "$@"
  run "V10 colored left-border accent" '\bborder-l-(2|4|8)\b[^"'"'"'`]*[[:space:]:]border-(l-)?((red|orange|amber|yellow|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-[0-9]+|(primary|accent|brand|success|warning|destructive|info)\b)|(^|["'"'"'`[:space:]])border-(l-)?((red|orange|amber|yellow|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-[0-9]+|(primary|accent|brand|success|warning|destructive|info)\b)[^"'"'"'`]* border-l-(2|4|8)\b|border-(left|inline-start)(-color)?[[:space:]]*:[^;}]*--(color-)?(primary|accent|brand|success|warning|destructive|info)\b' weak "$@"
  run "V11 generic status dot" '(size|h)-(1\.5|2|2\.5|3) (w-(1\.5|2|2\.5|3) )?rounded-full bg-(red|orange|amber|yellow|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|pink|rose|success|warning|destructive|info)' weak "$@"
  run "V12 decorative motion" 'hover:(scale|-translate-y|rotate)-|animate-(bounce|pulse|ping|spin)\b|group-hover:(scale|translate)' weak "$@"
  run "V13 icon stamp" '(rounded-(lg|xl|2xl)|rounded-full) [^"]*bg-(primary|accent|[a-z]+-(50|100))/?[0-9]*[^"]*(p-2|p-3|size-(8|9|10|12))' weak "$@"
  run "V15 arrow-glued stock CTA" '([Ll]earn [Mm]ore|LEARN MORE|[Gg]et [Ss]tarted|GET STARTED|[Bb]ook [Aa] [Dd]emo|BOOK A DEMO|[Ee]xplore [Nn]ow|EXPLORE NOW)[[:space:]]*(→|->|&rarr;)' weak "$@"
  run "V16 single italic word in heading" '<h[1-6][^>]*>[^<]*<(em|i)\b[^>]*>[^<]+</(em|i)>' weak "$@"
  run "V17 transition-all or 100vw/w-screen hazard" 'transition-all\b|transition[[:space:]]*:[[:space:]]*all\b|w-\[100vw\]|width[[:space:]]*:[[:space:]]*100vw\b|\b(min-)?w-screen\b' weak "$@"
  run "C2 verb slop in strings" '"[^"]*\b(Empower|Unlock|Supercharge|Elevate|Seamless(ly)?|Effortless(ly)?|Leverage|Robust|Delightful|Next-level|Game-chang)[^"]*"' strong "$@"
  run "C8 chat register" '"[^"]*(Welcome back!|Oops|Awesome|Great job|You.re all set!|Let.s get started!|Hooray|Yay)[^"]*"|>[^<]*![^<]*<' weak "$@"
  run "C1 aspirational headline" '"[^"]*\b(Work smarter|your potential|Take control|All in one place|Built for teams|Made simple|Reimagined?)\b[^"]*"' strong "$@"
  # shellcheck disable=SC2016
  if role_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      next if $file =~ /\.(?:css|scss)$/i;
      next if $file =~ /(?:^|\/)(?:components\/ui|primitives)\//i;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = undef;
      my $content = <$fh>;
      close $fh;
      next unless defined $content;
      while ($content =~ /<(?:div|span|ul|ol|nav|section|button)\b(?:[^>"\x27=]|=>|=(?!>)|"[^"]*"|\x27[^\x27]*\x27)*?(?<![A-Za-z0-9_-])role\s*=\s*["\x27](?:listbox|menu|menubar|dialog|alertdialog|tablist|tree|treegrid|toolbar|switch|slider|combobox|radiogroup)["\x27]/g) {
        my $prefix = substr($content, 0, $-[0]);
        my $ln = ($prefix =~ tr/\n//) + 1;
        my $snippet = substr($content, $-[0], $+[0] - $-[0]);
        $snippet =~ s/\s+/ /g;
        print "$file:$ln:$snippet\n";
      }
    }
    exit $status;
  '); then
    emit_hits "S12 hand-rolled ARIA widget role outside primitives" weak "$role_hits"
  else
    echo 'ui-tells: widget role scan failed' >&2
    return 2
  fi
  # shellcheck disable=SC2016
  if chat_scroll_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      next if $file =~ /\.(?:css|scss)$/i;
      next if $file =~ /(?:^|\/)(?:components\/ui|primitives)\//i;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = undef;
      my $content = <$fh>;
      close $fh;
      next unless defined $content;
      next unless ($file =~ /chat|message|transcript|assistant|conversation/i || $content =~ /\b(?:Message|Bubble|Transcript|Chat)\b/);
      my $hit_pos;
      if ($content =~ /(?:\bfunction\s+useStickToBottom\b|\b(?:const|let)\s+useStickToBottom\b)/) {
        $hit_pos = $-[0];
      } elsif ($content =~ /\bResizeObserver\b/) {
        my $pos = $-[0];
        if ($content =~ /\bnew\s+ResizeObserver\b/) {
          $pos = $-[0];
        }
        $hit_pos = $pos if ($content =~ /\bscrollHeight\b/ && $content =~ /\bscrollTop\b/);
      }
      if (defined $hit_pos) {
        my $prefix = substr($content, 0, $hit_pos);
        my $hit_ln = ($prefix =~ tr/\n//) + 1;
        print "$file:$hit_ln:custom chat scroll-follow hook or ResizeObserver scrollHeight/scrollTop loop\n";
      }
    }
    exit $status;
  '); then
    emit_hits "S13 hand-rolled chat scroll-follow" weak "$chat_scroll_hits"
  else
    echo 'ui-tells: chat scroll scan failed' >&2
    return 2
  fi
  # shellcheck disable=SC2016
  if inert_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      next if $file =~ /\.(?:css|scss)$/i;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = "\n";
      my $ln = 0;
      while (my $line = <$fh>) {
        $ln++;
        if (
          $line =~ /\bhref\s*=\s*["\x27]#["\x27]/ ||
          $line =~ /\b(?:onClick|onSubmit)\s*=\s*\{\s*(?:undefined|null|\(\s*\)\s*=>\s*(?:\{\s*\}|undefined|null))\s*\}/ ||
          $line =~ /<(?:button|a)\b[^>]*>[^<]*(?:\bTODO\b|coming soon|not implemented)[^<]*<\/(?:button|a)>/i
        ) {
          print "$file:$ln:$line";
        }
      }
      close $fh;
    }
    exit $status;
  '); then
    emit_hits "C6 inert or unfinished control" strong "$inert_hits"
  else
    echo 'ui-tells: inert control scan failed' >&2
    return 2
  fi
  # shellcheck disable=SC2016
  if state_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      next if $file =~ /\.(?:css|scss)$/i;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = undef;
      my $content = <$fh>;
      close $fh;
      next unless defined $content;
      next unless $content =~ /\b(?:fetch\s*\(|useQuery\s*\(|useSWR\s*\(|useLoaderData\s*\(|axios\.(?:get|post)\s*\()/;
      next unless $content =~ /<[A-Za-z]/ || $content =~ /\breturn\s*\(\s*</;
      my $fetch_ln = 1;
      if ($content =~ /\b(?:fetch\s*\(|useQuery\s*\(|useSWR\s*\(|useLoaderData\s*\(|axios\.(?:get|post)\s*\()/) {
        my $prefix = substr($content, 0, $-[0]);
        $fetch_ln = ($prefix =~ tr/\n//) + 1;
      }
      my @missing;
      push @missing, "loading" unless $content =~ /\b(?:loading|isLoading|isPending|pending|skeleton|Suspense)\b/i;
      push @missing, "empty" unless $content =~ /\b(?:empty|no results|no items|nothing here)\b|\.length\s*===?\s*0\b/i;
      push @missing, "error" unless $content =~ /\b(?:error|isError|failed|failure|ErrorBoundary)\b|\bcatch\s*\(/i;
      if (@missing) {
        print "$file:$fetch_ln:data-driven UI missing " . join(", ", @missing) . " state marker(s)\n";
      }
    }
    exit $status;
  '); then
    emit_hits "C6 data-driven view missing state markers" weak "$state_hits"
  else
    echo 'ui-tells: state marker scan failed' >&2
    return 2
  fi
  # shellcheck disable=SC2016
  if label_hits=$(find_sources "$@" | perl -CSD -e '
    local $/ = "\0";
    my $status = 0;
    my @intents = (
      ["sign-in",    qr/^(?:sign ?in|log ?in)$/],
      ["sign-up",    qr/^(?:sign ?up|create (?:an )?account|register|join(?: now| free)?)$/],
      ["start",      qr/^(?:get started|start(?: now| free)?|try (?:it|now|free))$/],
      ["save",       qr/^(?:save|save changes|apply|update)$/],
      ["cancel",     qr/^(?:cancel|dismiss|close)$/],
      ["delete",     qr/^(?:delete|remove|trash)$/],
      ["learn-more", qr/^(?:learn more|read more|see more|explore|discover)$/],
    );
    my %seen;
    my %first;
    while (my $file = <STDIN>) {
      chomp $file;
      next unless length $file;
      next if $file =~ /\.(?:css|scss)$/i;
      my $fh;
      unless (open $fh, "<:encoding(UTF-8)", $file) {
        warn "ui-tells: cannot read $file: $!\n";
        $status = 2;
        next;
      }
      local $/ = "\n";
      my $ln = 0;
      while (my $line = <$fh>) {
        $ln++;
        while ($line =~ /<(?:button|a|Button|Link)\b[^>]*>([^<{]{1,40})<\/(?:button|a|Button|Link)>/g) {
          my $raw = $1;
          $raw =~ s/[\x{1F300}-\x{1FAFF}\x{2600}-\x{27BF}\x{2B50}\x{2705}]//g;
          $raw =~ s/^\s+|\s+$//g;
          $raw =~ s/\s+/ /g;
          my $norm = lc($raw);
          for my $pair (@intents) {
            my ($name, $re) = @$pair;
            if ($norm =~ $re) {
              $seen{$name}{$norm} = 1;
              $first{$name} ||= "$file:$ln";
              last;
            }
          }
        }
      }
      close $fh;
    }
    for my $pair (@intents) {
      my $name = $pair->[0];
      my @labels = sort keys %{ $seen{$name} || {} };
      if (@labels > 1) {
        my $quoted = join(", ", map { "\"$_\"" } @labels);
        print "$first{$name}:conflicting labels for $name intent: $quoted\n";
      }
    }
    exit $status;
  '); then
    emit_hits "C10 conflicting action labels for one intent" weak "$label_hits"
  else
    echo 'ui-tells: label drift scan failed' >&2
    return 2
  fi
}
run_all "${targets[@]}"
if [ "$strong" -eq 1 ]; then echo; echo "ui-tells: strong hits found"; exit 1; fi
echo; echo "ui-tells: no strong hits"; exit 0
