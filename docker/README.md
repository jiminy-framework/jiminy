# Docker

Container definitions for JIMINY.

```text
docker/
├── Dockerfile.core
└── README.md
```

Preserve existing working Docker configurations. Do not invent Dockerfiles for
unsupported environments. Update Docker build contexts and `COPY` paths when
the repository structure changes, and update CI workflows and documented build
commands accordingly.

## Dockerfile.core

Core container for the JIMINY Python engine. Build from the repository root:

```bash
docker build -f docker/Dockerfile.core -t jiminy-core .
```
