# Avaliação e benchmarking

Os resultados registram versões, dispersão, cobertura, métricas e limitações.

```mermaid
flowchart TD
  A["Carregar snapshots, contratos e fixtures"] --> B{"Há versão aprovada?"}
  B -->|Sim| C["Usar Champion como Baseline"]
  B -->|Não| D["Selecionar controle justificado"]
  C --> E["Executar Baseline e candidata em condições comparáveis"]
  D --> E
  E --> F["Aplicar validators e, quando necessário, grader semântico independente"]
  F --> G{"Evidência comparável e suficiente?"}
  G -->|Sim| H["Agregar repetições e entregar evidência aos Quality Gates"]
  G -->|Não| I["Registrar falha ou limitação e bloquear promoção"]
```

[System Design](../system-design.md)
