# Contexto do sistema

O repositório central concentra autoria e publicação. O projeto consumidor controla sua adoção.

```mermaid
flowchart LR
  A["Autor de Skills"] --> S["SESH: catálogo, avaliação e evolução"]
  S --> P["Provider: execução autorizada"]
  P --> S
  S --> G["Maintainer central: revisão de publicação"]
  G --> R["Skill Registry: Releases imutáveis"]
  C["Maintainer consumidor"] --> D["Consumer Project: atualização isolada"]
  D -->|Consulta versões| R
```

[System Design](../system-design.md)
