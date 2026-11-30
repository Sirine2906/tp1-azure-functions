# TP 1 – Azure Functions (HTTP → Queue → Table)

Application serverless basée sur des événements, exécutée **en local** avec Azure Functions Core Tools et l'émulateur de stockage Azurite. Le projet est écrit en **Python** (modèle de programmation v2).

## Architecture

```
Requête HTTP POST
      │
      ▼
┌─────────────────┐     message JSON     ┌──────────────────────┐
│  http_to_queue  │ ───────────────────▶ │ Queue Storage        │
│  (HTTP Trigger) │                      │ file : "messages"    │
└─────────────────┘                      └──────────┬───────────┘
                                                    │ déclenche
                                                    ▼
                                         ┌─────────────────────┐     ┌──────────────────────┐
                                         │  queue_to_table     │ ──▶ │ Table Storage        │
                                         │  (Queue Trigger)    │     │ table : "Messages"   │
                                         └─────────────────────┘     └──────────────────────┘
```

| Fonction | Déclencheur | Rôle |
|---|---|---|
| `http_to_queue` | HTTP POST `/api/HttpToQueue` | Valide le JSON reçu et le publie dans la queue `messages` (réponse 202, ou 400 si le JSON est invalide) |
| `queue_to_table` | Message dans la queue `messages` | Lit le message et écrit une ligne dans la table `Messages` (`PartitionKey = messages`, `RowKey` = UUID) |

## Prérequis

- Visual Studio Code avec les extensions **Azure Functions**, **Azure Tools** et **Azurite**
- Python 3.12 (`python --version` ou `py --version`)
- Azure Functions Core Tools 4.x (`func --version`)

## Installation

```powershell
git clone https://github.com/Sirine2906/tp1-azure-functions.git
cd tp1-azure-functions
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si l'activation du venv est bloquée par PowerShell :

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Le fichier `local.settings.json` n'est pas versionné. Crée-le à la racine du projet :

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

## Lancement

1. Démarrer Azurite dans VS Code : `Ctrl+Shift+P`, puis **Azurite: Start** (les services Blob, Queue et Table doivent apparaître dans la barre d'état).
2. Dans un terminal avec le venv activé :

```powershell
func start
```

Les deux fonctions doivent être listées :

```
http_to_queue: [POST] http://localhost:7071/api/HttpToQueue
queue_to_table: queueTrigger
```

## Test

Dans un second terminal :

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:7071/api/HttpToQueue -ContentType "application/json" -Body '{"nom":"test","message":"bonjour"}'
```

Réponse attendue : `Message envoyé dans la queue`.

Test d'une requête invalide (réponse 400, « JSON invalide ») :

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:7071/api/HttpToQueue -ContentType "application/json" -Body 'pas du json'
```

## Résultats

Logs d'exécution : les deux fonctions s'exécutent à la suite et se terminent en `Succeeded`.

![Logs des fonctions](docs/logs.png)

Contenu de la table `Messages` (Azure Storage Explorer ou extension Azure de VS Code) :

![Table Messages](docs/table.png)

## Choix techniques

- **Bindings** plutôt que SDK de stockage : `queue_output` et `table_output` laissent le runtime gérer les connexions, ce qui garde le code court et lisible.
- **Azurite** émule Blob, Queue et Table en local, sans compte Azure ni coût.
- **`AzureWebJobsStorage`** pointe vers `UseDevelopmentStorage=true` ; en production, cette valeur serait remplacée par la chaîne de connexion d'un vrai compte de stockage.
- **`RowKey` en UUID** : chaque message produit une ligne unique, sans collision.

## Structure du projet

```
tp1-azure-functions/
├── function_app.py        # les deux fonctions
├── host.json
├── requirements.txt
├── local.settings.json    # non versionné
└── .gitignore
```