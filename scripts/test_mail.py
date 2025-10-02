import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv


def test_email_sending():
    """
    Charge les credentials depuis .env et tente d'envoyer un e-mail de test.
    """
    # Charger les variables du fichier .env
    load_dotenv()

    sender_email = os.getenv("SENDER_EMAIL")
    receiver_email = os.getenv("RECEIVER_EMAIL")
    password = os.getenv("SMTP_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")

    # Vérifier que toutes les variables sont présentes
    if not all([sender_email, receiver_email, password, smtp_server, smtp_port]):
        print("❌ ERREUR : Une ou plusieurs variables d'environnement sont manquantes.")
        print("   Veuillez vérifier votre fichier .env.")
        return

    # Créer le message
    subject = "Test de connexion SMTP depuis Python"
    body = "Si vous recevez cet e-mail, cela signifie que vos paramètres SMTP sont corrects !"
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = receiver_email

    # Tenter la connexion et l'envoi
    try:
        print(f"Tentative de connexion au serveur {smtp_server} sur le port {smtp_port}...")

        # On utilise SMTP_SSL pour le port 465 (connexion sécurisée dès le départ)
        with smtplib.SMTP_SSL(smtp_server, int(smtp_port)) as server:
            print("Connexion réussie. Tentative d'authentification...")
            server.login(sender_email, password)
            print("Authentification réussie. Envoi de l'e-mail...")
            server.send_message(msg)
            print("\n✅ SUCCÈS : E-mail de test envoyé !")

    except smtplib.SMTPAuthenticationError:
        print("\n❌ ERREUR D'AUTHENTIFICATION : Le nom d'utilisateur ou le mot de passe est incorrect.")
        print("   (Pour Gmail, assurez-vous d'utiliser un 'Mot de passe d'application').")
    except ConnectionRefusedError:
        print("\n❌ ERREUR DE CONNEXION : Connexion refusée par le serveur.")
        print("   Vérifiez que le nom du serveur SMTP et le port sont corrects.")
    except Exception as e:
        print(f"\n❌ UNE ERREUR INATTENDUE EST SURVENUE : {e}")


if __name__ == "__main__":
    test_email_sending()