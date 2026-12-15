Generated files, ignored by git:

- `hotel-4tier.json`: the visualizer scene from `o4t export` (see
  [Running](../docs/running.md#export)).
- `state/`: `state.ttl`, the instances after the events applied with `o4t apply`. Later commands
  continue from it; delete the folder, or pass `--fresh`, to start again from `data/`.
- lesson work folders created by the class (see [the class](../docs/class/README.md)).
