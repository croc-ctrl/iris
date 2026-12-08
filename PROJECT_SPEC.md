# Iris — Project Specification

## 1. Objective

Develop a local, near-real-time visual intelligence system that interprets its environment from continuous video streams.

The initial focus is visual perception, with an architecture that can progressively incorporate tracking, temporal reasoning, knowledge representation, memory and adaptive behavior.

## 2. Core principles

- Privacy and safety by design.
- Local inference using open-source models.
- Modular, extensible architecture.
- Empirical evaluation of model and system performance.
- Prioritize working prototypes and development momentum over premature optimization.
- Keep hardware and infrastructure costs reasonable.

## 3. Functional requirements

- Receive continuous video over a local Wi-Fi network.
- Support both open-vocabulary and closed-vocabulary object recognition.
- Perform inference at near-real-time rates.
- Visualize detected objects, bounding boxes and confidence scores.
- Support configurable perception models and inference parameters.
- Enable experimentation with alternative models and architectures.

## 4. Privacy and safety requirements

- Process video locally.
- Do not transmit video or derived observations to external services by default.
- Do not persist captured video or images by default.
- Keep camera credentials and sensitive configuration outside version control.
- Treat network isolation and hardware trust as explicit deployment requirements.
- Make data collection, retention and external communication explicit and controllable.

## 5. Initial development platform

- Apple Silicon Mac M4 with 16 GB unified memory.
- Reolink network camera.
- Python, PyTorch, OpenCV and Hugging Face Transformers.
- MPS acceleration where supported.
- OWLv2 as the initial open-vocabulary detection baseline.

The initial Reolink-based prototype will eventually transition to a more controllable camera platform, potentially using Raspberry Pi and a dedicated network router.

## 6. Development roadmap

### Phase 1 — Working perception baseline

- Establish reliable video ingestion.
- Integrate OWLv2 with the live video stream.
- Visualize inference results.
- Measure inference latency, throughput and detection quality.
- Establish a reproducible development environment.

### Phase 2 — Perception experiments

- Evaluate alternative open-vocabulary and closed-vocabulary models.
- Investigate resolution, frame sampling and inference frequency.
- Evaluate accuracy, latency and resource consumption trade-offs.
- Explore temporal consistency and object tracking.

### Phase 3 — System architecture

- Separate video ingestion, perception and visualization components.
- Introduce explicit interfaces between components.
- Develop asynchronous processing where empirically justified.
- Establish repeatable system-level evaluations.

### Phase 4 — Privacy-hardened infrastructure

- Evaluate controllable camera hardware.
- Isolate the camera network.
- Verify external network communication restrictions.
- Assess data handling and system security.

## 7. Current status

A preliminary prototype has demonstrated live video ingestion from the Reolink camera and open-vocabulary detection using OWLv2.

A new reproducible development environment has been established using uv, Git, VS Code, Jupyter, Ruff and pytest.

The immediate next milestone is to reproduce the working prototype within the new project structure.