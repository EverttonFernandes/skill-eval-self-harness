# Adoção com HITL 2

A aprovação pertence ao projeto consumidor, que conserva sua branch e alterações locais.

```mermaid
flowchart TD
  A["Consultar Releases e comparar versões"] --> B{"Atualização solicitada e compatível?"}
  B -->|Não| Z["Manter versão instalada"]
  B -->|Sim| C["Validar hashes e preparar branch isolada"]
  C --> D{"Preparação concluída?"}
  D -->|Não| F["Registrar falha e preservar estado local"]
  D -->|Sim| E["Atualizar manifesto e lockfile e preparar PR consumidora"]
  E --> G{"HITL 2: consumidor aprovou?"}
  G -->|Não| Z
  G -->|Sim| H["Adotar o pin revisado"]
  H -->|Rollback solicitado| I["Preparar restauração do pin anterior para revisão"]
```

[System Design](../system-design.md)
