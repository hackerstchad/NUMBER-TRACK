#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NUMBER-TRACK - Client Telegram Avancé
Créé par GONI (Tchad)
Version: 1.0

Interface avancée pour interagir avec des bots Telegram de manière éthique.
"""

import os
import sys
import json
import time
import asyncio
import requests
from datetime import datetime
from urllib.parse import quote

# Chargement des variables d'environnement
from dotenv import load_dotenv
load_dotenv()

# Tentative d'imports optionnels
HAS_RICH = False
HAS_QRCODE = False
HAS_PHONENUMBERS = False

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich import box
    HAS_RICH = True
except ImportError:
    pass

try:
    import qrcode
    HAS_QRCODE = True
except ImportError:
    pass

try:
    import phonenumbers
    from phonenumbers import geocoder, carrier, timezone
    HAS_PHONENUMBERS = True
except ImportError:
    pass

# Console Rich ou fallback
if HAS_RICH:
    console = Console()

# Couleurs ANSI
class Colors:
    RED = '\033[91m'
    DARK_RED = '\033[31m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

# Bannière
BANNER = f"""
{Colors.CYAN}{Colors.BOLD}
    ███╗   ██╗██╗   ██╗███╗   ███╗██████╗ ███████╗██████╗     ████████╗██████╗  █████╗  ██████╗██╗  ██╗
    ████╗  ██║██║   ██║████╗ ████║██╔══██╗██╔════╝██╔══██╗    ╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝
    ██╔██╗ ██║██║   ██║██╔████╔██║██████╔╝█████╗  ██████╔╝       ██║   ██████╔╝███████║██║     █████╔╝ 
    ██║╚██╗██║██║   ██║██║╚██╔╝██║██╔══██╗██╔══╝  ██╔══██╗       ██║   ██╔══██╗██╔══██║██║     ██╔═██╗ 
    ██║ ╚████║╚██████╔╝██║ ╚═╝ ██║██║  ██║███████╗██║  ██║       ██║   ██║  ██║██║  ██║╚██████╗██║  ██╗
    ╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝       ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝
{Colors.END}
{Colors.BLUE}  ═══ CLIENT TELEGRAM AVANCÉ POUR BOTS PUBLICS ═══{Colors.END}
{Colors.YELLOW}  Créé par GONI - Hacker Tchadien | Usage éthique uniquement{Colors.END}
"""

class NumberTrack:
    def __init__(self):
        self.token = os.getenv('TELEGRAM_BOT_TOKEN', '')
        self.base_url = f"https://api.telegram.org/bot{self.token}" if self.token else ""
        self.chat_history = {}
        self.saved_bots = self.load_saved_bots()
        self.conversation_log = []
        
    def clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def print_banner(self):
        self.clear()
        print(BANNER)
        
    def log(self, msg, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            "INFO": Colors.CYAN,
            "SUCCESS": Colors.GREEN,
            "WARNING": Colors.YELLOW,
            "DANGER": Colors.RED,
            "CRITICAL": Colors.MAGENTA
        }
        color = colors.get(level, Colors.WHITE)
        print(f"{Colors.BOLD}[{timestamp}]{Colors.END} {color}[{level}]{Colors.END} {msg}")
        self.conversation_log.append({
            "timestamp": timestamp,
            "level": level,
            "message": msg
        })
        
    def load_saved_bots(self):
        try:
            if os.path.exists('saved_bots.json'):
                with open('saved_bots.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.log(f"Erreur chargement des bots sauvegardés: {e}", "WARNING")
        return {}
        
    def save_bots(self):
        try:
            with open('saved_bots.json', 'w', encoding='utf-8') as f:
                json.dump(self.saved_bots, f, indent=2)
        except Exception as e:
            self.log(f"Erreur sauvegarde des bots: {e}", "WARNING")
            
    def print_menu(self):
        menu_items = [
            ("1", "🤖 Configurer token bot", "Définir le token Telegram Bot"),
            ("2", "💬 Envoyer message à un bot", "Interagir avec un bot public"),
            ("3", "📜 Historique", "Voir les conversations sauvegardées"),
            ("4", "🤖 Gérer les bots", "Ajouter/Lister/Supprimer des bots"),
            ("5", "📱 Valider un numéro", "Analyser un numéro de téléphone"),
            ("6", "🔗 Générer QR Code", "Créer un QR code pour un lien Telegram"),
            ("7", "📊 Statistiques", "Voir les statistiques d'utilisation"),
            ("8", "💾 Exporter les logs", "Sauvegarder les conversations en JSON"),
            ("9", "ℹ️ Vérifier token", "Tester la validité du token configuré"),
            ("10", "🌐 Ouvrir un bot dans navigateur", "Générer le lien web d'un bot"),
            ("0", "🚪 Quitter", "Fermer NUMBER-TRACK")
        ]
        
        if HAS_RICH:
            table = Table(title="MENU PRINCIPAL NUMBER-TRACK", box=box.DOUBLE_EDGE)
            table.add_column("ID", style="cyan bold", justify="center")
            table.add_column("Module", style="blue bold")
            table.add_column("Description", style="white")
            for item in menu_items:
                table.add_row(item[0], item[1], item[2])
            console.print(Panel(table, border_style="cyan"))
        else:
            print(f"\n{Colors.CYAN}{Colors.BOLD}╔════════════════════════════════════════════════════════╗")
            print(f"║          MENU PRINCIPAL NUMBER-TRACK                   ║")
            print(f"╚════════════════════════════════════════════════════════╝{Colors.END}\n")
            for item in menu_items:
                print(f"  {Colors.YELLOW}[{item[0]}]{Colors.END} {Colors.BLUE}{item[1]:<35}{Colors.END} - {item[2]}")
        print()
        
    def get_input(self, prompt):
        return input(f"{Colors.GREEN}{Colors.BOLD}[NUMBER-TRACK] ➜ {Colors.END}{prompt}")
        
    def configure_token(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}🤖 CONFIGURATION DU TOKEN{Colors.END}\n")
        
        print("Pour obtenir un token:")
        print("  1. Ouvrez Telegram et recherchez @BotFather")
        print("  2. Envoyez /newbot")
        print("  3. Suivez les instructions")
        print("  4. Copiez le token fourni\n")
        
        token = self.get_input("Entrez votre token Telegram Bot: ").strip()
        if token:
            self.token = token
            self.base_url = f"https://api.telegram.org/bot{token}"
            
            # Sauvegarder dans .env
            try:
                with open('.env', 'w', encoding='utf-8') as f:
                    f.write(f"TELEGRAM_BOT_TOKEN={token}\n")
                    f.write("DEFAULT_CHAT_ID=\n")
                    f.write("DEBUG=false\n")
                self.log("Token sauvegardé dans .env", "SUCCESS")
            except Exception as e:
                self.log(f"Erreur sauvegarde: {e}", "WARNING")
        else:
            self.log("Token vide - configuration annulée", "WARNING")
            
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def check_token(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}ℹ️ VÉRIFICATION DU TOKEN{Colors.END}\n")
        
        if not self.token:
            self.log("Aucun token configuré", "DANGER")
            self.get_input("Appuyez sur Entrée pour continuer...")
            return
            
        try:
            response = requests.get(f"{self.base_url}/getMe", timeout=10)
            data = response.json()
            
            if data.get('ok'):
                bot = data['result']
                self.log(f"Token valide ✓", "SUCCESS")
                self.log(f"Nom du bot: {bot.get('first_name', 'N/A')}", "INFO")
                self.log(f"Username: @{bot.get('username', 'N/A')}", "INFO")
                self.log(f"ID du bot: {bot.get('id', 'N/A')}", "INFO")
            else:
                self.log(f"Token invalide: {data.get('description', 'Erreur inconnue')}", "DANGER")
        except Exception as e:
            self.log(f"Erreur de vérification: {e}", "DANGER")
            
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def send_message_to_bot(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}💬 ENVOYER UN MESSAGE À UN BOT{Colors.END}\n")
        
        if not self.token:
            self.log("Veuillez d'abord configurer un token", "WARNING")
            self.get_input("Appuyez sur Entrée pour continuer...")
            return
            
        print("Bots sauvegardés:")
        if self.saved_bots:
            for i, (name, info) in enumerate(self.saved_bots.items(), 1):
                print(f"  {i}. @{name} (Chat ID: {info.get('chat_id', 'N/A')})")
        else:
            print("  Aucun bot sauvegardé")
            
        bot_username = self.get_input("\nUsername du bot (sans @): ").strip()
        if not bot_username:
            self.log("Username invalide", "WARNING")
            return
            
        message = self.get_input("Message à envoyer: ").strip()
        if not message:
            self.log("Message vide", "WARNING")
            return
            
        # Pour envoyer un message, nous avons besoin du chat_id
        # Si le bot a été contacté, on peut utiliser getUpdates
        chat_id = None
        if bot_username in self.saved_bots:
            chat_id = self.saved_bots[bot_username].get('chat_id')
            
        if not chat_id:
            self.log("Récupération des mises à jour pour trouver le chat_id...", "INFO")
            try:
                response = requests.get(f"{self.base_url}/getUpdates", timeout=10)
                data = response.json()
                if data.get('ok') and data.get('result'):
                    for update in data['result']:
                        if 'message' in update:
                            chat_id = update['message']['chat']['id']
                            self.saved_bots[bot_username] = {'chat_id': chat_id}
                            self.save_bots()
                            break
            except Exception as e:
                self.log(f"Erreur récupération updates: {e}", "DANGER")
                
        if not chat_id:
            self.log("Impossible de trouver le chat_id. Avez-vous déjà démarré une conversation avec ce bot ?", "DANGER")
            self.log("Ouvrez @Truecallertobot dans Telegram et envoyez /start", "INFO")
            self.get_input("Appuyez sur Entrée pour continuer...")
            return
            
        try:
            payload = {
                'chat_id': chat_id,
                'text': message
            }
            response = requests.post(f"{self.base_url}/sendMessage", json=payload, timeout=10)
            data = response.json()
            
            if data.get('ok'):
                self.log(f"Message envoyé avec succès ✓", "SUCCESS")
                self.log(f"Chat ID: {chat_id}", "INFO")
                
                # Sauvegarder dans l'historique
                if bot_username not in self.chat_history:
                    self.chat_history[bot_username] = []
                self.chat_history[bot_username].append({
                    'date': datetime.now().isoformat(),
                    'from': 'me',
                    'message': message
                })
            else:
                self.log(f"Échec envoi: {data.get('description', 'Erreur inconnue')}", "DANGER")
        except Exception as e:
            self.log(f"Erreur envoi: {e}", "DANGER")
            
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def show_history(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}📜 HISTORIQUE DES CONVERSATIONS{Colors.END}\n")
        
        if not self.chat_history:
            self.log("Aucune conversation enregistrée", "WARNING")
        else:
            for bot, messages in self.chat_history.items():
                print(f"\n{Colors.YELLOW}@{bot}:{Colors.END}")
                for msg in messages:
                    print(f"  [{msg['date']}] {msg['from']}: {msg['message']}")
                    
        self.get_input("\nAppuyez sur Entrée pour continuer...")
        
    def manage_bots(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}🤖 GESTION DES BOTS{Colors.END}\n")
        
        print("1. Ajouter un bot")
        print("2. Lister les bots")
        print("3. Supprimer un bot")
        print("4. Retour")
        
        choice = self.get_input("Choix: ").strip()
        
        if choice == '1':
            username = self.get_input("Username du bot (sans @): ").strip()
            chat_id = self.get_input("Chat ID (optionnel): ").strip()
            if username:
                self.saved_bots[username] = {'chat_id': chat_id if chat_id else None}
                self.save_bots()
                self.log(f"Bot @{username} ajouté", "SUCCESS")
        elif choice == '2':
            if self.saved_bots:
                for name, info in self.saved_bots.items():
                    print(f"  @{name} - Chat ID: {info.get('chat_id', 'Non défini')}")
            else:
                self.log("Aucun bot sauvegardé", "WARNING")
        elif choice == '3':
            username = self.get_input("Username du bot à supprimer: ").strip()
            if username in self.saved_bots:
                del self.saved_bots[username]
                self.save_bots()
                self.log(f"Bot @{username} supprimé", "SUCCESS")
            else:
                self.log("Bot non trouvé", "WARNING")
                
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def validate_phone(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}📱 VALIDATION DE NUMÉRO{Colors.END}\n")
        
        if not HAS_PHONENUMBERS:
            self.log("Module phonenumbers non installé. Installez: pip install phonenumbers", "DANGER")
            self.get_input("Appuyez sur Entrée pour continuer...")
            return
            
        phone = self.get_input("Entrez un numéro avec indicatif (ex: +23512345678): ").strip()
        if not phone:
            return
            
        try:
            parsed = phonenumbers.parse(phone)
            valid = phonenumbers.is_valid_number(parsed)
            region = geocoder.description_for_number(parsed, "fr")
            oper = carrier.name_for_number(parsed, "fr")
            tz = timezone.time_zones_for_number(parsed)
            fmt = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            
            print(f"\n{Colors.GREEN}Numéro formaté:{Colors.END} {fmt}")
            print(f"{Colors.GREEN}Valide:{Colors.END} {'Oui' if valid else 'Non'}")
            print(f"{Colors.GREEN}Pays/Région:{Colors.END} {region}")
            print(f"{Colors.GREEN}Opérateur:{Colors.END} {oper}")
            print(f"{Colors.GREEN}Fuseaux horaires:{Colors.END} {', '.join(tz)}")
            
        except Exception as e:
            self.log(f"Erreur analyse: {e}", "DANGER")
            
        self.get_input("\nAppuyez sur Entrée pour continuer...")
        
    def generate_qr(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}🔗 GÉNÉRATEUR DE QR CODE{Colors.END}\n")
        
        if not HAS_QRCODE:
            self.log("Module qrcode non installé. Installez: pip install qrcode", "DANGER")
            self.get_input("Appuyez sur Entrée pour continuer...")
            return
            
        bot_username = self.get_input("Username du bot (sans @): ").strip()
        if not bot_username:
            return
            
        link = f"https://t.me/{bot_username}"
        filename = f"qr_{bot_username}.png"
        
        try:
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(link)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(filename)
            self.log(f"QR Code généré: {filename}", "SUCCESS")
            self.log(f"Lien: {link}", "INFO")
        except Exception as e:
            self.log(f"Erreur génération QR: {e}", "DANGER")
            
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def show_stats(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}📊 STATISTIQUES{Colors.END}\n")
        
        print(f"{Colors.GREEN}Bots sauvegardés:{Colors.END} {len(self.saved_bots)}")
        print(f"{Colors.GREEN}Conversations:{Colors.END} {len(self.chat_history)}")
        print(f"{Colors.GREEN}Messages loggés:{Colors.END} {len(self.conversation_log)}")
        print(f"{Colors.GREEN}Token configuré:{Colors.END} {'Oui' if self.token else 'Non'}")
        print(f"{Colors.GREEN}Heure actuelle:{Colors.END} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        self.get_input("\nAppuyez sur Entrée pour continuer...")
        
    def export_logs(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}💾 EXPORT DES LOGS{Colors.END}\n")
        
        filename = f"number_track_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        export_data = {
            "tool": "NUMBER-TRACK",
            "author": "GONI - Hacker Tchadien",
            "exported_at": datetime.now().isoformat(),
            "chat_history": self.chat_history,
            "saved_bots": self.saved_bots,
            "logs": self.conversation_log
        }
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2)
            self.log(f"Logs exportés: {filename}", "SUCCESS")
        except Exception as e:
            self.log(f"Erreur export: {e}", "DANGER")
            
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def open_bot_web(self):
        self.print_banner()
        print(f"{Colors.CYAN}{Colors.BOLD}🌐 LIEN WEB D'UN BOT{Colors.END}\n")
        
        bot_username = self.get_input("Username du bot (sans @): ").strip()
        if not bot_username:
            return
            
        link = f"https://t.me/{bot_username}"
        self.log(f"Lien web: {link}", "SUCCESS")
        
        if self.get_input("Ouvrir dans le navigateur ? (o/n): ").lower() == 'o':
            try:
                import webbrowser
                webbrowser.open(link)
                self.log("Navigateur ouvert", "SUCCESS")
            except Exception as e:
                self.log(f"Erreur ouverture navigateur: {e}", "DANGER")
                
        self.get_input("Appuyez sur Entrée pour continuer...")
        
    def run(self):
        while True:
            self.print_banner()
            self.print_menu()
            choice = self.get_input("Choisissez une option: ").strip()
            
            if choice == '1':
                self.configure_token()
            elif choice == '2':
                self.send_message_to_bot()
            elif choice == '3':
                self.show_history()
            elif choice == '4':
                self.manage_bots()
            elif choice == '5':
                self.validate_phone()
            elif choice == '6':
                self.generate_qr()
            elif choice == '7':
                self.show_stats()
            elif choice == '8':
                self.export_logs()
            elif choice == '9':
                self.check_token()
            elif choice == '10':
                self.open_bot_web()
            elif choice == '0':
                self.log("Fermeture de NUMBER-TRACK...", "INFO")
                break
            else:
                self.log("Option invalide", "WARNING")
                time.sleep(1)


def main():
    app = NumberTrack()
    try:
        app.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Interruption par l'utilisateur{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}Erreur fatale: {e}{Colors.END}")


if __name__ == "__main__":
    main()