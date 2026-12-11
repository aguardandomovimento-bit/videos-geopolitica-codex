import json, sys
print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': 'REGRA FIXA DO USUARIO: responda em ATE 3 LINHAS, so falha/decisao/fim; sem tabelas, sem listas longas; aviso automatico sem novidade = nao responder. Registre tudo que ele pedir.'}}))
