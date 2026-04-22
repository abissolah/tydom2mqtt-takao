# tydom2mqtt-takao

Add-on Home Assistant personnalisé pour `tydom2mqtt` avec support Takao.

## Structure

- `repository.yaml`: métadonnées du dépôt d'add-ons
- `tydom2mqtt_takao/`: add-on Home Assistant

## Utilisation (Home Assistant)

1. Pousser ce dépôt sur GitHub.
2. Dans Home Assistant: **Paramètres > Modules complémentaires > Boutique > ... > Dépôts**.
3. Ajouter l'URL de ce dépôt.
4. Installer l'add-on **Tydom2MQTT Takao**.
5. Configurer les options (`TYDOM_*`, `MQTT_*`) puis démarrer.

## Notes

- Le `MQTT_HOST` doit être `homeassistant` dans HA OS.
- `LOG_LEVEL=DEBUG` est recommandé au premier démarrage.
