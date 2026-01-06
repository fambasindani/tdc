import re
from flask import Flask, jsonify
from imbox import Imbox
from bs4 import BeautifulSoup
import html
from datetime import datetime

app = Flask(__name__)

EMAIL = "berthier@cfoac.net"
PASSWORD = "F22raptor@"

@app.route('/fetch_emails', methods=['GET'])
def fetch_emails():
    emails = []  # Liste pour stocker les emails récupérés
    try:
        print("Tentative de connexion à Gmail...")
        with Imbox('mail.cfoac.net', username=EMAIL, password=PASSWORD) as imbox:
            print("Connexion réussie. Récupération des emails non lus...")
            messages = imbox.messages(unread=True)  # Récupérer uniquement les emails non lus
            
            for uid, message in messages:
                if len(emails) < 10:  # Récupérer jusqu'à 10 emails non lus
                    body = message.body.get('plain', '') or message.body.get('html', '') or ''
                    
                    if isinstance(body, list):
                        body = ' '.join(body)

                    # Nettoyer le corps HTML
                    cleaned_body = BeautifulSoup(body, "lxml").get_text()

                    # Décodez les entités HTML
                    cleaned_body = html.unescape(cleaned_body)  # Décoder les entités HTML

                    # Supprimer les nouvelles lignes et espaces inutiles
                    cleaned_body = re.sub(r'\s+', ' ', cleaned_body).strip()  # Remplacer plusieurs espaces ou nouvelles lignes par un espace unique

                    if isinstance(message.sent_from, list) and len(message.sent_from) > 0:
                        sender_email = message.sent_from[0].get('email', "Inconnu")
                    else:
                        sender_email = "Inconnu"

                    # Essayer d'analyser la date
                    date_str = str(message.date)  # Transformer en chaîne si ce n'est pas déjà fait
                    try:
                        # Tenter de convertir la chaîne en objet datetime
                        date_obj = datetime.strptime(date_str, '%a, %d %b %Y %H:%M:%S %z')
                        formatted_date = date_obj.strftime('%Y-%m-%d %H:%M:%S')  # Format souhaité
                    except ValueError:
                        # Si l'analyse échoue, laisser la date sous forme de chaîne brute
                        formatted_date = date_str

                    # Ajouter l'email à la liste
                    emails.append({
                        'from': sender_email,
                        'subject': message.subject,
                        'date': formatted_date,  # Utiliser la date formatée
                        'body': cleaned_body,     # Corps d'email propre sans balises <br>
                    })
                    
                    print(f"Email récupéré : {sender_email}, Sujet : {message.subject}")
                else:
                    break

            print(f"Nombre d'emails récupérés: {len(emails)}")
            # Retourner tous les emails non lus récupérés sous forme de JSON
            if emails:
                return jsonify(emails)  # Retourne tous les emails non lus récupérés
            else:
                return jsonify({'message': 'Aucun email non lu trouvé.'}), 404  # Aucun email non lu trouvé
    except Exception as e:
        print(f"Erreur : {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)