# Projet d'app iPhone avec xtool (sans Mac)

Ce dossier est un projet xtool : une app iPhone écrite en Swift avec SwiftUI, compilée sur Windows (WSL) ou Linux avec xtool, sans Xcode.

## Comment le projet est rangé

- `Package.swift` : le paquet Swift. La plateforme minimale est iOS 17.
- `xtool.yml` : la carte d'identité de l'app. `bundleID` est l'identifiant unique de l'app. Options possibles : `iconPath` (icône en .png), `infoPath` (un fichier Info.plist ajouté à celui que xtool génère), `resources`, `entitlementsPath`.
- `Sources/<NomDuProjet>/` : tout le code Swift. Le point d'entrée est le fichier qui contient `@main` (`struct <NomDuProjet>App: App`). L'écran principal est `ContentView.swift`.
- Il n'y a pas de projet Xcode (`.xcodeproj`), pas de storyboard et pas de simulateur.

## Règles

- SwiftUI uniquement, compatible iOS 17. N'utilise UIKit que si SwiftUI ne sait pas le faire, et dis-le.
- Ne crée jamais de `.xcodeproj`, de `.xcworkspace` ni de fichier propre à Xcode.
- Tout nouveau fichier `.swift` va dans `Sources/<NomDuProjet>/`.
- Pour enregistrer des données sur le téléphone, utilise `@AppStorage` ou un fichier JSON avec `Codable`. Pas de SwiftData (`@Model`) : les versions stables de xtool ne le gèrent pas encore.
- Ne change pas `bundleID` dans `xtool.yml` sans me le demander. Avec un compte Apple gratuit, on ne peut créer que 10 nouveaux identifiants d'app par semaine.
- Une permission (caméra, photos, micro, localisation) a besoin d'une phrase d'explication dans un `Info.plist`. Crée-le à la racine (par exemple `Info.plist`), ajoute `infoPath: Info.plist` dans `xtool.yml` et préviens-moi.
- Pas de nouvelle dépendance sans me demander. Si j'accepte, ajoute-la dans `Package.swift`.
- Aucune clé d'API, aucun mot de passe dans le code.
- Explique tes changements en mots simples : je ne suis pas développeur.

## Vérifier ton travail

- Compiler sans installer : `xtool dev build`
- Compiler et installer sur l'iPhone branché : `xtool dev`
- Après chaque modification, lance `xtool dev build` et corrige toutes les erreurs avant de me rendre la main.
- Tu ne vois pas l'écran de l'iPhone : termine en me disant précisément quoi toucher et ce que je dois voir pour vérifier que ça marche.
