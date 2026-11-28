# Workflow do Self-Harness Engine

O loop aplica limites a cada iteração. A avaliação tem acesso próprio aos contratos protegidos.

```mermaid
flowchart TD
  A["Descobrir Skills elegíveis"] --> B["Carregar Champion e referências aos contratos"]
  B --> C["Validar Baseline e avaliar Champion"]
  C --> D{"Há evidência suficiente, oportunidade e orçamento?"}
  D -->|Sim| E["Gerar candidata isolada"]
  E --> F["Avaliar candidata e comparar com Baseline"]
  F --> G{"Quality Gates satisfeitos?"}
  G -->|Sim| H["Registrar evidências e preparar proposta para HITL 1"]
  G -->|Não| I["Rejeitar candidata e registrar motivos"]
  I --> D
  D -->|Não| J["Encerrar com evidência e preservar Champion"]
```

[System Design](../system-design.md)
