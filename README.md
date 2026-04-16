# Checkpoint 1 — Comunicação Cliente-Servidor via TCP

> **Disciplina:** Sistemas Distribuídos  
> **Referência de arquitetura:** [Privyon](https://privyon.com.br) — Plataforma de auditoria de infraestrutura de TI em tempo real

---

## 1. Diagrama da Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                        REDE TCP/IP (localhost / LAN)                │
│                                                                     │
│   ┌────────────────────┐   JSON Request    ┌─────────────────────┐  │
│   │                    │ ─────────────────>│                     │  │
│   │  CLIENTE           │   TCP :9090       │  SERVIDOR           │  │
│   │  (Agente Privyon)  │                   │  (Backend Privyon)  │  │
│   │  client.py         │ <─────────────────│  server.py          │  │
│   │                    │   JSON Response   │                     │  │
│   └────────────────────┘                   └─────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

**Camadas envolvidas:**

| Camada OSI        | Tecnologia usada                        |
|-------------------|-----------------------------------------|
| Aplicação         | Protocolo próprio JSON (sobre TCP)      |
| Transporte        | TCP (orientado à conexão, confiável)    |
| Rede              | IPv4 (127.0.0.1 ou IP da máquina)      |
| Enlace/Física     | Loopback (lo) ou placa de rede real     |

---

## 2. Justificativa da Topologia

A topologia escolhida é **Cliente-Servidor ponto a ponto**, onde um único servidor centralizado aguarda conexões e múltiplos clientes podem se conectar simultaneamente (via threading).

### Por que Cliente-Servidor?

Esta escolha reflete diretamente a arquitetura do **Privyon**, onde:

- **Agentes coletores** (clientes) rodam nas máquinas monitoradas, coletam dados de infraestrutura e enviam ao backend.
- **Backend central** (servidor) recebe, processa e armazena as informações de auditoria.

A topologia centralizada é adequada porque:

1. **Controle único de estado:** o servidor é a fonte de verdade dos dados auditados.
2. **Escalabilidade horizontal dos clientes:** novos agentes se conectam sem alterar o servidor.
3. **Simplicidade de deployment:** o servidor fica exposto em uma única porta conhecida (9090).
4. **Orientação à conexão (TCP):** garante entrega ordenada e sem perdas, essencial para dados de auditoria.

### Por que TCP e não UDP?

Em sistemas de auditoria, perder uma mensagem significa perder um evento de segurança. O TCP garante:
- Entrega garantida (retransmissão automática)
- Ordem dos pacotes
- Controle de fluxo e congestionamento

---

## 3. Exemplo do Protocolo de Comunicação

O protocolo é baseado em **JSON sobre TCP**. Cada mensagem é um objeto JSON completo enviado em uma única operação de `send`.

### 3.1 Requisição (Cliente → Servidor)

```json
{
    "type": "audit_request",
    "host": "servidor-web-01",
    "payload": "ping",
    "client_timestamp": "2026-04-16T10:00:00Z"
}
```

### 3.2 Resposta (Servidor → Cliente) — Sucesso

```json
{
    "type": "audit_response",
    "status": "ok",
    "message": "Solicitação recebida e processada pelo servidor Privyon",
    "echo": "ping",
    "server_timestamp": "2026-04-16T10:00:00.123Z"
}
```

### 3.3 Resposta (Servidor → Cliente) — Erro

```json
{
    "type": "error",
    "status": "error",
    "message": "Formato de mensagem inválido: Expecting value: line 1 column 1 (char 0)",
    "server_timestamp": "2026-04-16T10:00:00.456Z"
}
```

### 3.4 Fluxo de Comunicação

```
Cliente                                 Servidor
   │                                        │
   │──── TCP SYN ──────────────────────────>│
   │<─── TCP SYN-ACK ──────────────────────│
   │──── TCP ACK ──────────────────────────>│  ← Conexão estabelecida
   │                                        │
   │──── JSON (audit_request) ─────────────>│  ← Dados da auditoria
   │                                        │  ← Servidor processa
   │<─── JSON (audit_response) ─────────────│  ← Resposta
   │                                        │
   │──── TCP FIN ──────────────────────────>│
   │<─── TCP FIN-ACK ───────────────────────│  ← Conexão encerrada
```

---

## 4. Dicionário de Dados

### 4.1 Mensagem de Requisição (`audit_request`)

| Campo              | Tipo     | Obrigatório | Descrição                                                  | Exemplo                        |
|--------------------|----------|-------------|-------------------------------------------------------------|--------------------------------|
| `type`             | `string` | Sim         | Tipo da mensagem. Valor fixo: `"audit_request"`            | `"audit_request"`              |
| `host`             | `string` | Sim         | Identificador do host sendo auditado                        | `"servidor-web-01"`            |
| `payload`          | `string` | Sim         | Conteúdo da mensagem / dado enviado pelo agente            | `"ping"` ou dado coletado      |
| `client_timestamp` | `string` | Sim         | Data/hora UTC de envio, formato ISO 8601                   | `"2026-04-16T10:00:00Z"`       |

### 4.2 Mensagem de Resposta de Sucesso (`audit_response`)

| Campo              | Tipo     | Obrigatório | Descrição                                                  | Exemplo                        |
|--------------------|----------|-------------|-------------------------------------------------------------|--------------------------------|
| `type`             | `string` | Sim         | Tipo da mensagem. Valor fixo: `"audit_response"`           | `"audit_response"`             |
| `status`           | `string` | Sim         | Status da operação: `"ok"` ou `"error"`                    | `"ok"`                         |
| `message`          | `string` | Sim         | Descrição legível do resultado                              | `"Solicitação recebida..."`    |
| `echo`             | `string` | Sim         | Eco do campo `payload` recebido                            | `"ping"`                       |
| `server_timestamp` | `string` | Sim         | Data/hora UTC de resposta, formato ISO 8601                | `"2026-04-16T10:00:00.123Z"`  |

### 4.3 Mensagem de Erro (`error`)

| Campo              | Tipo     | Obrigatório | Descrição                                                  | Exemplo                        |
|--------------------|----------|-------------|-------------------------------------------------------------|--------------------------------|
| `type`             | `string` | Sim         | Tipo da mensagem. Valor fixo: `"error"`                    | `"error"`                      |
| `status`           | `string` | Sim         | Valor fixo: `"error"`                                      | `"error"`                      |
| `message`          | `string` | Sim         | Descrição do erro encontrado                               | `"Formato de mensagem inválido"`|
| `server_timestamp` | `string` | Sim         | Data/hora UTC do erro, formato ISO 8601                    | `"2026-04-16T10:00:00.456Z"`  |

---

## 5. Como Executar

### Pré-requisitos
- Python 3.8+
- Nenhuma biblioteca externa necessária (apenas stdlib)

### Passo 1 — Iniciar o servidor

```bash
python server.py
```

Saída esperada:
```
=======================================================
  Servidor Privyon - Checkpoint 1 (Sistemas Distribuídos)
=======================================================
[*] Escutando em 0.0.0.0:9090 — aguardando clientes...
```

### Passo 2 — Executar o cliente (em outro terminal)

```bash
# Uso básico
python client.py

# Uso com argumentos: python client.py <host_alvo> <payload>
python client.py servidor-web-01 "verificar_portas"
```

Saída esperada no cliente:
```
=======================================================
  Agente Privyon - Checkpoint 1 (Sistemas Distribuídos)
=======================================================
[*] Conectando a 127.0.0.1:9090...
[✓] Conexão TCP estabelecida com 127.0.0.1:9090
[>] Mensagem enviada:
    {"type": "audit_request", "host": "servidor-web-01", ...}

[<] Resposta recebida do servidor:
{
    "type": "audit_response",
    "status": "ok",
    ...
}

[✓] Comunicação bem-sucedida!
```

### Testar em rede local (duas máquinas)

No `client.py`, altere a linha:
```python
SERVER_HOST = '127.0.0.1'
```
para o IP da máquina que roda o servidor:
```python
SERVER_HOST = '192.168.x.x'
```

---

## 6. Estrutura do Repositório

```
checkpoint1/
├── server.py       # Servidor TCP com suporte a múltiplos clientes (threading)
├── client.py       # Cliente TCP que envia requisição de auditoria
└── README.md       # Este arquivo
```

---

## 7. Referência de Arquitetura — Privyon

O projeto foi desenvolvido seguindo os mesmos princípios arquiteturais do **Privyon** (https://privyon.com.br), plataforma de auditoria de infraestrutura de TI em tempo real com IA:

- **Agente coletor** → equivalente ao `client.py`, roda nos hosts monitorados
- **Backend central** → equivalente ao `server.py`, centraliza e processa os dados
- **Protocolo JSON sobre TCP** → garante interoperabilidade e facilidade de extensão
- **Threading no servidor** → permite múltiplos agentes simultâneos

---

*Checkpoint 1 — Comunicação em rede funcional comprovada.*
