# Record a CLI demo with VHS

Commit `demo.tape` next to the CLI code so changes to the command and its recording can be
reviewed together. Use demo data and a relative output path. Pin the shell, font size, width,
and height. Wait for visible output with `Wait`. Use `Sleep` only for deliberate reading holds.

```text
Output demo.mp4
Set Shell "bash"
Set FontSize 18
Set Width 960
Set Height 540

Type "my-cli --help"
Enter
Wait /Usage:/
```

1. From the directory where the demo will run, use
   `python3 -B -I <skill-dir>/scripts/check_tape.py demo.tape --strict` (exit `0` clean or
   warnings only, `1` errors or warnings under `--strict`, `2` unreadable or non-regular
   tape). Review every typed command, prerequisite, input, and output path yourself. Static
   lint only checks selected directives.
2. Get explicit user approval before executing the tape commands, including through
   `vhs demo.tape`. Get authorization before installing `vhs` or `ttyd`. After changing the
   CLI code or tape, review the changes and rerun `vhs demo.tape` within that approval.
3. Inspect the resulting video and check the opening, visible result, and ending. Verify the
   encoded dimensions, frame rate, and duration, and review the sampled contact sheets.

   ```sh
   ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate:format=duration -of json demo.mp4
   python3 -B -I <skill-dir>/scripts/contact_sheet.py demo.mp4 demo-review
   shasum -a 256 demo.tape demo.mp4
   git rev-parse HEAD
   ```

4. Record the tape SHA-256, output SHA-256, and full HEAD SHA with the review evidence. If the
   render includes uncommitted changes, record that too. Get explicit user approval before
   attaching any visual to a PR.

See the [VHS command reference](https://github.com/charmbracelet/vhs/blob/v0.11.0/README.md).
