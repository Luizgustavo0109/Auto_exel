# Guia de Contribuição

Obrigado por considerar contribuir com este projeto! Para manter a qualidade e facilitar a colaboração, siga estas orientações.

## Fluxo de Trabalho
- Crie branches a partir de `develop`: `feature/<descricao-curta>`
- Envie Pull Requests para `develop`
- Use mensagens de commit descritivas (imperativo), ex.: `Adiciona validação de tamanho de arquivo`
- Vincule issues quando aplicável

## Padrões de Código
- Siga o estilo do projeto existente
- Mantenha mudanças focadas e pequenas
- Adicione logs quando útil para diagnósticos
- Não versione segredos (`.env`), nem arquivos gerados (`staticfiles/`, `logs/`)

## Testes e CI
- Garanta que o workflow de CI passe: `python manage.py check` e `check --deploy`
- Execute migrações localmente: `python manage.py migrate`

## Revisão
- Descreva claramente o problema e a solução
- Anexe capturas de tela para mudanças de UI
- Liste impactos de segurança e performance quando relevante

## Publicação
- Use tags semânticas: `vX.Y.Z`
- Crie releases com notas de versão

## Suporte
- Em caso de dúvidas, abra uma issue descrevendo contexto, passos para reproduzir e logs relevantes