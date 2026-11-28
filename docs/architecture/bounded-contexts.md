# Fronteiras de domínio

Um **módulo arquitetural** delimita responsabilidade e dependências de implementação. Um **DDD Bounded Context** é uma fronteira em que o vocabulário e o modelo têm significado próprio. Um **Skill Knowledge Context** agrupa Skills por conhecimento e ownership, como `global`, `java`, `python`, `clinic-ai` ou `payment-service`. Vários contextos de conhecimento usam os mesmos módulos e o mesmo Self-Harness Engine.

| Fronteira candidata | Vocabulário e ownership | Contrato e dependência |
| --- | --- | --- |
| Catálogo e autoria | Skill, contexto, snapshot, dependência. Autores e mantenedores de contexto. | Entrega identidade e snapshots para avaliação. Context Management e Skill Management operam sobre o catálogo. |
| Avaliação e evolução | Contrato, Baseline, Champion, Challenger e evidência. Curadores controlam contratos. O otimizador controla candidatas temporárias. | Avaliação recebe snapshots de autoria e produz evidências para gates e governança. O otimizador recebe somente diagnósticos autorizados. |
| Publicação e governança | Candidata elegível, aprovação e Release. Maintainers centrais controlam publicação. | Consome evidência e aprovação da revisão exata e entrega manifestos imutáveis ao Registry. |
| Consumo e distribuição | Subscription, pin, lockfile e adoção. O consumidor controla seu estado. | Lê manifestos publicados e resolve conteúdo por versão e hash. A aprovação central é uma precondição da publicação. A aprovação da adoção pertence ao consumidor. |

CLI, CI/CD Integration, Observability e Provider Adapters atravessam fronteiras por contratos explícitos. A proposta usa essas fronteiras para esclarecer modelos e ownership. Separação adicional exige diferenças demonstráveis na linguagem, nas regras ou no ciclo de mudança. Veja o [System Design](system-design.md) e o [ADR de Logical Contexts](../adr/0003-logical-skill-contexts.md).
