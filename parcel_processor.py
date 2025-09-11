import xml.etree.ElementTree as ET
from database_manager import DatabaseManager

class Parcel:
    def __init__(self, weight, value, recipient):
        self.weight = weight
        self.value = value
        self.recipient = recipient

class Recipient:
    def __init__(self, name, address):
        self.name = name
        self.address = address

class Address:
    def __init__(self, street, house_number, postal_code, city):
        self.street = street
        self.house_number = house_number
        self.postal_code = postal_code
        self.city = city

class ParcelProcessor:
    def __init__(self, xml_file):
        self.xml_file = xml_file

    def parse_and_save(self):
        tree = ET.parse(self.xml_file)
        root = tree.getroot()
        with DatabaseManager() as db:
            for parcel_node in root.findall('.//Parcel'):
                weight = float(parcel_node.find('Weight').text)
                value = float(parcel_node.find('Value').text)
                recipient_node = parcel_node.find('Receipient')
                name = recipient_node.find('Name').text
                address_node = recipient_node.find('Address')
                street = address_node.find('Street').text
                house_number = address_node.find('HouseNumber').text
                postal_code = address_node.find('PostalCode').text
                city = address_node.find('City').text
                address = Address(street, house_number, postal_code, city)
                recipient = Recipient(name, address)
                recipient_id = db.save_recipient_and_get_id(recipient)
                parcel = Parcel(weight, value, recipient)
                db.save_parcel(parcel, recipient_id)