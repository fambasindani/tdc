from flask import Flask, jsonify
from imbox import Imbox

app = Flask(__name__)

# Remplacez par vos informations d'identification de Gmail
EMAIL = "josiane.epi@gmail.com"  # Votre adresse email Gmail
PASSWORD = "txtuvmxtjumrzrdc"  # Utilisez un mot de passe d'application si 2FA est activé

@app.route('/fetch_emails', methods=['GET'])
def fetch_emails():
    emails = []  # Liste pour stocker les emails récupérés
    try:
        print("Tentative de connexion à Gmail...")
        # Se connecter à la boîte de réception Gmail
        with Imbox('imap.gmail.com', username=EMAIL, password=PASSWORD) as imbox:
            print("Connexion réussie. Récupération des emails non lus...")
            # Obtenir les emails non lus
            messages = imbox.messages(unread=True)
            for uid, message in messages:
                emails.append({
                    'from': message.sent_from[0]['email'],  # Adresse de l'expéditeur
                    'subject': message.subject,  # Sujet de l'email
                    'date': str(message.date),  # Date d'envoi
                    'body': message.body['plain'] if 'plain' in message.body else message.body['html'],  # Corps de l'email
                })
            print(f"Nombre d'emails récupérés: {len(emails)}")  # Afficher le nombre d'emails récupérés
            return jsonify(emails)  # Retourner les emails sous forme de JSON
    except Exception as e:
        print(f"Erreur : {str(e)}")  # Imprimer l'erreur dans la console
        return jsonify({'error': str(e)}), 500  # Retourner une erreur en cas d'échec

if __name__ == '__main__':
    app.run(debug=True)  # Lancer l'application avec le mode débogage activé