"""
Cliente TCP - Checkpoint 1
Inspirado no agente coletor do Privyon (envia dados de auditoria ao backend)
"""

import socket
import json
import datetime
import sys

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 9090


def send_audit_request(host_target: str = "localhost", payload: str = "ping") -> dict:
    """
    Envia uma requisição de auditoria ao servidor e retorna a resposta.

    :param host_target: Identificador do host sendo auditado
    :param payload:     Mensagem/dado a ser enviado ao servidor
    :return:            Dicionário com a resposta do servidor
    """
    request = {
        "type": "audit_request",
        "host": host_target,
        "payload": payload,
        "client_timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }

    print("=" * 55)
    print("  Agente Privyon - Checkpoint 1 (Sistemas Distribuídos)")
    print("=" * 55)
    print(f"[*] Conectando a {SERVER_HOST}:{SERVER_PORT}...")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((SERVER_HOST, SERVER_PORT))
        print(f"[✓] Conexão TCP estabelecida com {SERVER_HOST}:{SERVER_PORT}")

        message = json.dumps(request, ensure_ascii=False)
        s.sendall(message.encode('utf-8'))
        print(f"[>] Mensagem enviada:\n    {message}\n")

        raw_response = s.recv(4096).decode('utf-8')
        response = json.loads(raw_response)

        print("[<] Resposta recebida do servidor:")
        print(json.dumps(response, indent=4, ensure_ascii=False))

        if response.get("status") == "ok":
            print("\n[✓] Comunicação bem-sucedida!")
        else:
            print("\n[!] Servidor retornou erro.")

        return response


if __name__ == "__main__":
    host   = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    msg    = sys.argv[2] if len(sys.argv) > 2 else "ping"
    send_audit_request(host, msg)
