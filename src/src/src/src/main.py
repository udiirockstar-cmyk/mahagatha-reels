name: run-video-pipeline

on:
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install tools
        run: |
          sudo apt-get update
          sudo apt-get install -y ffmpeg fonts-lohit-deva
          pip install -r requirements.txt

      - name: Run main script
        run: |
          mkdir -p stories
          cp day*.json stories/
          export PYTHONPATH=$(find . -name "tts.py" -printf "%h:")$(find . -name "video.py" -printf "%h:")$(find . -name "post.py" -printf "%h:")
          python src/src/src/src/main.py day01

      - name: Save video
        uses: actions/upload-artifact@v4
        with:
          name: video
          path: output/
