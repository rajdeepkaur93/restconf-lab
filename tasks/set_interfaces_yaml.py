import logging
import requests
from requests.auth import HTTPBasicAuth
import json
import yaml

logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')

USER = 'student'
PASS = 'Meilab123'

def set_interface_r1_r2(host, interface_name, ip, netmask):
    BASE_URL = 'http://{0}/restconf/api/running/'.format(host)
    url = BASE_URL + 'interfaces/interface/' + interface_name
    auth = HTTPBasicAuth(USER, PASS)
    headers = {
        'Accept': 'application/vnd.yang.data+json',
        'Content-Type': 'application/vnd.yang.data+json'
    }
    data = {
        "ietf-interfaces:interface": {
            "name": interface_name,
            "description": "Changed through Restconf",
            "type": "iana-if-type:ethernetCsmacd",
            "enabled": 'true',
            "ietf-ip:ipv4": {
                "address": [
                    {
                        "ip": ip,
                        "netmask": netmask
                    }
                ]
            },
            "ietf-ip:ipv6": {}
        }
    }
    logging.info(f"Setting {interface_name} on {host} to {ip}")
    response = requests.put(url, auth=auth, headers=headers, data=json.dumps(data))
    if response.status_code == 204:
        logging.info(f"Success! {interface_name} on {host} set to {ip}")
    else:
        logging.error(f"Failed on {host} - {interface_name}, Code: {response.status_code}")
        logging.error(response.text)

def set_interface_r3(host, interface_name, ip, netmask):
    BASE_URL = 'http://{0}/restconf/api/running/'.format(host)
    auth = HTTPBasicAuth(USER, PASS)
    headers = {
        'Accept': 'application/vnd.yang.data+json',
        'Content-Type': 'application/vnd.yang.data+json'
    }

    # Step 1: Set interface
    url = BASE_URL + 'interfaces/interface/' + interface_name
    data = {
        "ietf-interfaces:interface": {
            "name": interface_name,
            "description": "Changed through Restconf",
            "type": "iana-if-type:ethernetCsmacd",
            "enabled": True
        }
    }
    logging.info(f"Setting {interface_name} on {host}")
    response = requests.put(url, auth=auth, headers=headers, data=json.dumps(data))

    # Step 2: Set IP separately
    url_ip = BASE_URL + 'interfaces/interface/' + interface_name + '/ip:ipv4'
    data_ip = {
        "ip:ipv4": {
            "address": [
                {
                    "ip": ip,
                    "netmask": netmask
                }
            ]
        }
    }
    logging.info(f"Setting IP {ip} on {interface_name} on {host}")
    response_ip = requests.put(url_ip, auth=auth, headers=headers, data=json.dumps(data_ip))
    if response_ip.status_code == 204:
        logging.info(f"Success! {interface_name} on {host} set to {ip}")
    else:
        logging.error(f"Failed on {host} - {interface_name}, Code: {response_ip.status_code}")
        logging.error(response_ip.text)

# Load YAML file
with open('routers.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Loop through routers and interfaces
for router in config['routers']:
    host = router['management_ip']
    name = router['name']
    logging.info(f"--- Configuring {name} ({host}) ---")
    for interface in router['interfaces']:
        if name == 'R3':
            set_interface_r3(
                host,
                interface['name'],
                interface['ip'],
                interface['netmask']
            )
        else:
            set_interface_r1_r2(
                host,
                interface['name'],
                interface['ip'],
                interface['netmask']
            )
