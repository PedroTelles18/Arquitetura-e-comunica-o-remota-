"""
Servidor TCP - Checkpoint 1
Inspirado na arquitetura do Privyon (backend receptor de dados de auditoria)
"""

import socket
import json
import datetime
import threading

HOST = '0.0.0.0'
PORT = 9090


def handle_client(conn, addr):
    """Processa a conexão de um cliente em thread separada."""
    print(f"[+] Conexão recebida de {addr[0]}:{addr[1]}")

    with conn:
        raw = conn.recv(4096).decode('utf-8')
        if not raw:
            return

        print(f"[>] Dados brutos recebidos: {raw}")

        try:
            request = json.loads(raw)
            print(f"[✓] Mensagem decodificada: tipo={request.get('type')} | host={request.get('host')} | payload={request.get('payload')}")

            response = {
                "type": "audit_response",
                "status": "ok",
                "message": "Solicitação recebida e processada pelo servidor Privyon",
                "echo": request.get("payload", ""),
                "server_timestamp": datetime.datetime.utcnow().isoformat() + "Z"
            }

        except json.JSONDecodeError as e:
            print(f"[!] Erro ao decodificar JSON: {e}")
            response = {
                "type": "error",
                "status": "error",
                "message": f"Formato de mensagem inválido: {str(e)}",
                "server_timestamp": datetime.datetime.utcnow().isoformat() + "Z"
            }

        payload = json.dumps(response, ensure_ascii=False)
        conn.sendall(payload.encode('utf-8'))
        print(f"[<] Resposta enviada para {addr[0]}:{addr[1]}: {payload}\n")


def main():
    print("=" * 55)
    print("  Servidor Privyon - Checkpoint 1 (Sistemas Distribuídos)")
    print("=" * 55)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"[*] Escutando em {HOST}:{PORT} — aguardando clientes...\n")

        while True:
            conn, addr = srv.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()


if __name__ == "__main__":
    main()
