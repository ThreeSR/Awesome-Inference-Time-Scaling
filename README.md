# Website (gh-pages branch)

This branch holds the website for [Awesome-Inference-Time-Scaling](https://github.com/ThreeSR/Awesome-Inference-Time-Scaling) (the paper list itself lives on `master`), a curated paper list of inference-time and test-time scaling.

Live at https://threesr.github.io/Awesome-Inference-Time-Scaling/

The page is static: `index.html` renders `papers.json`, which is generated from the paper list README.

## Updating

After the paper list changes, regenerate the data and push:

```
python3 build_data.py <path to a master checkout>/README.md
git add papers.json && git commit -m "Sync papers" && git push
```

Sister list: [Awesome Visual Tool-Use Agents](https://openvlharness.github.io/awesome-visual-tool-use-agent/).
