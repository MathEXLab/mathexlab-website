---
title: "Software"
description: "Open-source code from MathEXLab"
layout: "software"
menu:
  main:
    weight: 5

# The packages come in groups, each shown under its `title`. One entry per package under `packages`.
# `summary` follows the description of the repository on GitHub. `language`, `license` and `papers`
# are optional.
# `logo` is the picture shown for the package: its icon, its name and the lab's name, made from
# `icon` by scripts/software_logos/make_logos.py. Without `logo` the icon is shown above the name.
groups:
  - title: "Forecasting"
    packages:
      - name: "PCNN-GCM"
        icon: "/images/software/pcnn-gcm.svg"
        logo: "/images/software/pcnn-gcm-logo.svg"
        summary: "CondensNet, a self-adaptive physical constraint neural network architecture with a condensation correction network (ConCorrNet), for global climate models."
        language: "Fortran"
        license: "GNU General Public License v3.0"
        repo: "https://github.com/MathEXLab/PCNN-GCM"
        papers:
          - title: "CondensNet: Enabling stable long-term climate simulations via hybrid deep learning models with adaptive physical constraints"
            url: "https://www.nature.com/articles/s41612-025-01269-5"

      - name: "DAW"
        icon: "/images/software/daw.svg"
        logo: "/images/software/daw-logo.svg"
        summary: "Codebase for DAW: Dynamics-Aware Weighting for Deep Learning Forecasts of Chaotic Systems."
        language: "Python"
        repo: "https://github.com/MathEXLab/DAW"
        papers:
          - title: "Dynamics-Aware Weighting for Deep Learning Forecasts of Chaotic Systems"
            url: "https://arxiv.org/abs/2608.22277"

  - title: "Data Analysis"
    packages:
      - name: "PySPOD"
        icon: "/images/software/pyspod.svg"
        logo: "/images/software/pyspod-logo.svg"
        summary: "A Python package for spectral proper orthogonal decomposition (SPOD)."
        language: "Python"
        license: "MIT License"
        repo: "https://github.com/MathEXLab/PySPOD"
        papers:
          - title: "PySPOD: A python package for spectral proper orthogonal decomposition (SPOD)"
            url: "https://joss.theoj.org/papers/10.21105/joss.02862.pdf"
          - title: "Unlocking massively parallel spectral proper orthogonal decompositions in the PySPOD package"
            url: "https://www.sciencedirect.com/science/article/abs/pii/S0010465524001693"

      - name: "TLR"
        icon: "/images/software/tlr.svg"
        logo: "/images/software/tlr-logo.svg"
        summary: "Python code and Jupyter notebooks for time-lagged recurrence, a data-driven method to estimate the predictability of dynamical systems."
        language: "Python"
        repo: "https://github.com/MathEXLab/TLR"
        papers:
          - title: "Time-lagged recurrence: A data-driven method to estimate the predictability of dynamical systems"
            url: "https://www.pnas.org/doi/abs/10.1073/pnas.2420252122"

      - name: "DyEM"
        icon: "/images/software/dyem.svg"
        logo: "/images/software/dyem-logo.svg"
        summary: "Dynamical error metrics for assessing and analyzing machine learning forecasts."
        language: "Python"
        repo: "https://github.com/MathEXLab/DyEM"
        papers:
          - title: "Dynamical errors in machine learning forecasts"
            url: "https://www.sciencedirect.com/science/article/pii/S096007792501389X"

      - name: "ATEMPO"
        icon: "/images/software/atempo.svg"
        logo: "/images/software/atempo-logo.svg"
        summary: "Official implementation of ATEMPO: Amortized Transfer Entropy Model Per-Lag Over-Time."
        language: "Python"
        license: "MIT License"
        repo: "https://github.com/MathEXLab/ATEMPO"
        papers:
          - title: "ATEMPO: Amortized Transfer Entropy Model Per-lag Over-Time"
            url: "https://arxiv.org/abs/2610.36536"

      - name: "MMTT-Bench"
        icon: "/images/software/mmtt-bench.svg"
        logo: "/images/software/mmtt-bench-logo.svg"
        summary: "Implementation of \"When Does Text Inform? Benchmarking Information-Theoretic Metrics for Multimodal Time-Series Forecasting\"."
        language: "Python"
        license: "MIT License"
        repo: "https://github.com/MathEXLab/MMTT-Bench"
        papers:
          - title: "When Does Text Inform? Benchmarking Information-Theoretic Metrics for Multimodal Time-Series Forecasting"
            url: "https://arxiv.org/abs/2609.11282"

---

The code behind our papers is on GitHub, at [github.com/MathEXLab](https://github.com/MathEXLab).
