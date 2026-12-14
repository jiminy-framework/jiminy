# Legacy notebooks

These nine notebooks predate the Phase VI-C reorganization.  They are preserved
for historical reproduction and comparison with the original demonstrations.
They are **not** maintained as the primary learning path; use the notebooks in
the numbered directories instead.

## Notebooks

| Notebook | Original topic |
|---|---|
| `demo_COMMA2026_jair.ipynb` | Conference demonstration of JIMINY. |
| `demo_COMMA_jiminy_example.ipynb` | Conference demonstration example. |
| `example_jair.ipynb` | JAIR normative example. |
| `example_usage.ipynb` | General API usage example. |
| `jair_authority.ipynb` | Stakeholder authority example. |
| `jiminy_example.ipynb` | Early JIMINY example. |
| `turtlebot3_lidar_attacked_peer.ipynb` | TurtleBot3 peer-attack scenario. |
| `turtlebot3_lidar_attacked_stop.ipynb` | TurtleBot3 stop scenario. |
| `turtlebot3_obstacle.ipynb` | TurtleBot3 obstacle scenario. |

## Migration notes

- The notebooks were moved from the flat `notebooks/` directory into
  `notebooks/legacy/`.
- Relative paths were updated from `../scenarios` to `../../scenarios` and from
  `os.path.abspath("..")` to `os.path.abspath("../..")` so the notebooks can
  still locate scenario files.
- The notebooks are preserved without rewriting their reasoning content.
- They are not executed by the Phase VI-C smoke/standard validation tiers.
  If you run them, use the repository virtual environment and expect historical
  output and formatting.
- The legacy notebooks may rely on older APIs or historical assumptions; the
  new notebooks are the authoritative demonstrations.
