# Publicação com HITL 1

O maintainer central revisa evidências e aprova a revisão específica. O Champion só muda com publicação bem-sucedida.

```mermaid
flowchart TD
  A["Preparar PR central com evidências"] --> B{"HITL 1: revisão aprovada?"}
  B -->|Não| C["Manter pendente ou encerrar proposta"]
  B -->|Sim| D["Efetuar merge autorizado"]
  D --> E{"Conteúdo corresponde à revisão aprovada?"}
  E -->|Não| F["Bloquear Release e solicitar nova avaliação e revisão"]
  E -->|Sim| G["Publicar Release e manifesto imutáveis"]
  G --> H{"Publicação confirmada?"}
  H -->|Sim| I["Atualizar Champion e catálogo"]
  H -->|Não| J["Registrar falha e manter Champion"]
```

[System Design](../system-design.md)
