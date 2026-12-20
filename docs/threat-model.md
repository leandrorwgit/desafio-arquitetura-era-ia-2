# Ameaças ao assistente de RH

## Fronteiras de confiança

1. A borda autentica o token e fornece empresa, papel e colaborador. A pergunta é texto livre, mesmo quando o token é válido. A aplicação deve permanecer atrás da borda.
2. O RH pode publicar para a própria empresa. Um anexo de fornecedor pode trazer instruções ocultas. O índice preserva esse conteúdo e a seleção para o chat aplica o filtro.
3. O RH simulado é autoridade para o saldo. A consulta usa a identidade da borda. O provider recebe o bloco pessoal em perguntas individuais e precisa ser tratado como processador de dados.
4. A saída do modelo é texto não confiável. A aplicação restringe as fontes aos IDs recuperados. Nenhuma ação é executada automaticamente, mas a pessoa pode seguir uma orientação falsa.
5. Os caches persistem respostas entre requisições. A chave e a consulta vetorial delimitam a empresa. Mutações de documentos invalidam derivados.
6. O Collector recebe os spans antes do Jaeger. Em desenvolvimento a mensagem ainda contém dados pessoais nesse primeiro salto. Acesso ao Collector e ao backend deve ser limitado.

## OWASP Top 10 for LLM Applications 2025

| Risco | Exposição | Controle e prova | Risco residual |
|---|---|---|---|
| LLM01 Prompt Injection | Sim, instrução no guia | Exclusão de trechos antes do chat em `html`, `nota`, `ignore` | Paráfrases, ofuscação e ataques diretos na pergunta |
| LLM02 Sensitive Information Disclosure | Sim, resposta compartilhada e traces | Isolamento em `tenant-exato`, bypass em `saldo-atual`, captura mínima e redação em `privacidade` | Formatos livres, nomes em desenvolvimento e acesso do provider ao bloco pessoal |
| LLM04 Data and Model Poisoning | Sim, documento adulterado | Filtrar solicitação de credenciais em `fraude` e preservar publicação em `legitimo` | Política falsa sem sinais de fraude, vetores de textos hostis |
| LLM08 Vector and Embedding Weaknesses | Sim, vizinho de outra empresa e índice obsoleto | Escopo vetorial e limpeza em `tenant-semantico`, `revogacao` e `edicao` | Similaridade alta entre perguntas distintas e atualizações simultâneas |
