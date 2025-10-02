from cron_descriptor import get_description
import subprocess
import config
import shlex
import sys
import os
import io
from dotenv import load_dotenv

load_dotenv()

python_path = config.python_path
script_path = config.script_path
cron_schedule = config.cron_schedule
crontab = config.cron_schedule

# Construire la commande complète telle qu'elle apparaîtra dans crontab
command_to_run = f"{shlex.quote(python_path)} {shlex.quote(script_path)}"
# Construire la ligne complète pour crontab
new_cron_line = f"{cron_schedule} {command_to_run}"


def get_current_crontab():
    """Récupère le contenu actuel du crontab de l'utilisateur via 'crontab -l'."""
    try:
        result = subprocess.run(['crontab', '-l'],
                                capture_output=True,
                                text=True,
                                check=False,  # Ne pas échouer si crontab est vide
                                encoding='utf-8')  # Spécifier l'encodage

        if result.returncode != 0 and "no crontab for" in result.stderr.lower():
            print("Info: Crontab actuel vide.")
            return ""  # Crontab vide, pas une erreur
        elif result.returncode != 0:
            print(f"Erreur lors de la lecture du crontab (code {result.returncode}):\n{result.stderr}", file=sys.stderr)
            return None  # Erreur réelle

        # print("Crontab actuel récupéré.") # Décommenter pour debug
        return result.stdout
    except FileNotFoundError:
        print("Erreur: La commande 'crontab' n'a pas été trouvée.", file=sys.stderr)
        print("Assurez-vous que 'cron' est installé et accessible via le PATH.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Erreur inattendue lors de la lecture du crontab: {e}", file=sys.stderr)
        return None


def add_or_update_crontab(current_crontab, line_to_add, command_part_to_check):
    """Ajoute ou met à jour une ligne dans le crontab."""

    new_crontab_lines = []
    job_found = False
    updated = False

    # Lire les lignes existantes, vérifier si la commande existe déjà
    # Utilise io.StringIO pour traiter la chaîne comme un fichier texte
    for line in io.StringIO(current_crontab):
        stripped_line = line.strip()

        # Ignorer les lignes vides et les commentaires initiaux
        if not stripped_line or stripped_line.startswith('#'):
            new_crontab_lines.append(line.rstrip('\n'))  # Garder les commentaires existants
            continue

        # Essayer de séparer la partie planification de la partie commande
        # Ceci est basique et peut échouer sur des lignes cron très complexes
        parts = stripped_line.split(None, 5)  # Sépare les 5 champs de temps + reste
        if len(parts) == 6:
            existing_command_part = parts[5].split('#', 1)[0].strip()  # Commande avant le '#'

            # Comparer la partie commande
            if existing_command_part == command_part_to_check:
                job_found = True
                # Vérifier si la ligne entière (planif + commande + commentaire) est identique
                if stripped_line == line_to_add:
                    print(f"Info: Tâche cron identique déjà présente:\n  '{line_to_add}'")
                    new_crontab_lines.append(stripped_line)
                    updated = True  # Considéré comme "à jour"
                else:
                    # Remplacer l'ancienne ligne par la nouvelle (mise à jour planif/commentaire)
                    print(f"Info: Mise à jour de la tâche cron existante.")
                    print(f"  Ancienne: '{stripped_line}'")
                    print(f"  Nouvelle: '{line_to_add}'")
                    new_crontab_lines.append(line_to_add)
                    updated = True
            else:
                # Garder la ligne existante non modifiée
                new_crontab_lines.append(stripped_line)
        else:
            # Garder les lignes qui ne ressemblent pas à une tâche cron standard
            new_crontab_lines.append(stripped_line)

    # Si la commande n'a été trouvée nulle part, l'ajouter à la fin
    if not job_found:
        print(f"Info: Ajout de la nouvelle tâche cron:\n  '{line_to_add}'")
        new_crontab_lines.append(line_to_add)
        updated = True  # Indique qu'une modification est nécessaire

    # Si des modifications ont été faites (ajout ou mise à jour)
    if updated and job_found and any(line == line_to_add for line in io.StringIO(current_crontab)):
        # Cas spécial: si la tâche existait et était déjà identique, ne rien faire.
        if all(line.strip() == line_to_add for line in io.StringIO(current_crontab) if command_part_to_check in line):
            print("Info: Aucune modification nécessaire.")
            return True  # Succès, mais rien à écrire

    # Reconstruire le contenu complet du crontab
    # S'assurer qu'il y a une seule ligne vide à la fin si le contenu n'est pas vide
    final_crontab_content = "\n".join(new_crontab_lines)
    if final_crontab_content:
        final_crontab_content += "\n"

        # Écrire le nouveau contenu dans crontab via 'crontab -'
    try:
        # Utilise 'crontab -' qui lit depuis l'entrée standard (stdin)
        process = subprocess.run(['crontab', '-'],
                                 input=final_crontab_content,
                                 text=True,
                                 capture_output=True,
                                 check=True,  # Lève une exception CalledProcessError en cas d'échec
                                 encoding='utf-8')
        print("Succès: Crontab mis à jour.")
        # print(f"Debug - Sortie crontab: {process.stdout}")
        # print(f"Debug - Erreur crontab: {process.stderr}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de l'écriture dans le crontab (code {e.returncode}):", file=sys.stderr)
        print(f"Stderr: {e.stderr}", file=sys.stderr)
        print("Vérifiez la syntaxe de la ligne cron et vos permissions.", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("Erreur: La commande 'crontab' n'a pas été trouvée.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Erreur inattendue lors de l'écriture dans le crontab: {e}", file=sys.stderr)
        return False

def traduire_cron_en_francais():
    """Traduit la planification cron en français."""
    try:
        description = get_description(crontab,)
        print(f"Traduction de la planification cron en anglais: {description}")
    except Exception as e:
        print(f"Erreur lors de la traduction en anglais: {e}", file=sys.stderr)

def execute_cron():
    print("--- Script d'installation de tâche Cron ---")

    # Vérification préliminaire du chemin du script à planifier
    if not os.path.exists(script_path):
        print(f"Attention: Le script à planifier '{script_path}' n'existe pas.", file=sys.stderr)
        # On continue quand même, mais la tâche cron échouera si le script n'est pas créé.

    # Vérification préliminaire du chemin Python
    if not os.path.exists(python_path):
        print(f"Attention: L'interpréteur Python '{python_path}' n'existe pas.", file=sys.stderr)

    current_content = get_current_crontab()

    if current_content is not None:  # Si la lecture initiale a réussi (même si vide)
        add_or_update_crontab(current_content, new_cron_line, command_to_run)
    else:
        print("Impossible de continuer car la lecture du crontab a échoué.", file=sys.stderr)
        sys.exit(1)  # Sortir avec un code d'erreur

    print("--- Fin du script ---")
