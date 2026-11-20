# Fixes for repurpose-long-video

Mean 9.09, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description in user-intent words. Example: 'Cut shorts, reels or highlight clips from a long talk, podcast or webinar the user owns: picks self-contained moments, checks context, reframes to vertical, captions and exports with an edit list.' Spend the remaining characters on a routing clause (see boundary_clarity).
- **boundary_clarity** 7: Add 'Not for new or animated films (motion-film), thumbnails or covers (thumbnail-production), or campaign planning and post copy (content-marketing, distribution-draft)' to the description. Add 'clipping existing long footage: repurpose-long-video' to the motion-film and thumbnail-production descriptions.
- **token_economy** 9: Keep provenance only in sources.md. Keep the full command and its flags in one place (SKILL.md step 5) and have the reference point to it.
- **procedural_clarity** 9: In step 6, say to extend by editing the candidate bounds and rerunning the selector to a new selection file. In step 7, define the crop path summary (for example a fixed [x,y,w,h] or keyframed boxes in encoded pixels) and how it becomes the crop plan row.
- **currency_consistency** 7.5: Make one owner of the edit-list fields. Either have export_clips.py record selection file, rank and aspect, or have step 9 say the agent adds a separate, versioned review record beside edit-list.json. Add '"repurpose-long-video": ["motion-film"]' to packs.json companions.
- **evaluation_readiness** 7.5: Add a small eval set: a transcript fixture with a clip whose meaning flips on a later 'but', a dangling-pronoun opener, and a rights-unclear brief. Write assertions a judge can grade (drop or extend, stop and ask). Record one with-and-without run per authoring.md:105-117.
