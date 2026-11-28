# Arquitetura de componentes

As setas indicam chamadas ou dependências entre módulos conceituais.

```mermaid
flowchart LR
  CI["CI/CD Integration: gatilhos"] --> SM["Skill Management: validação"]
  SM --> CM["Context Management: catálogo por contexto"]
  CM --> R["Skill Registry: versões e descoberta"]
  CI --> SH["Self-Harness Engine: evolução"]
  SH --> R
  SH --> B["Benchmark Engine: comparação"]
  B --> E["Eval Engine: execução de contratos"]
  E --> P["Provider Adapters: execução externa"]
  B --> O["Observability: evidências e métricas"]
  SH --> Q["Quality Gate Engine: decisão"]
  B -->|Entrega evidências versionadas| Q
  Q --> O
  SH -->|Candidata elegível| G["Governance: revisão humana"]
  CI --> RM["Release Management: publicação"]
  RM -->|Verifica aprovação| G
  RM --> R
  CLI["CLI: operações sob demanda"] --> D["Distribution and Subscription: resolução de versões"]
  D --> R
  D -->|Valida revisão de adoção| G
```

[System Design](../system-design.md)
