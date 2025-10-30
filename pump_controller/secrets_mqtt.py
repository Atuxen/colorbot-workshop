class MQTT_CLASS():
    def __init__(self, colorbot_id):
        self.colorbot_id = colorbot_id 

        # MQTT configuration settings
        self.BROKER_HOST = "ad4f7ebd5715403691c1876f43e8829b.s1.eu.hivemq.cloud"
        self.PORT = 8883
        self.USERNAME = "kartoffel"
        self.PASSWORD = "Kartoffelchip1"
        self.update_topics(colorbot_id)

    def update_topics(self, colorbot_id):
        self.TOPIC_CMD = f"colorbot-{colorbot_id}/command"
        self.TOPIC_DATA = f"colorbot-{colorbot_id}/data"
        self.STATUS_TPC = f"machines/colorbot-{colorbot_id}/status"

        # Insert the wifi ssid send over serial to the colorbot
        #wifi_name = "wifi_ssid"
        #wifi_pass = "wifi_password"