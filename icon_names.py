"""Esya adi -> robrun.info simge dosyasi (en/guides/collections sayfasindaki eslesme)."""
KAYNAK = "https://robrun.info/shared/items/{}.webp"
_HAM = """
alcohol_1=Black Pirate Bottle|alcohol_8=Severka Bottle|alcohol_4=Happy Forester Bottle|alcohol_box_1=Alcohol
car_parts_6=Spark Plugs|car_parts_2=Car Headlight|car_parts_4=DW-04|car_spare_parts_1=Car Parts
equipment_4=Field Ration|equipment_1=Laser Rangefinder|equipment_2=Binoculars|equip_carbine_1=Carabiner Set
weapon_cleaning_1=Gun Cleaning Kit|gun_grease_1=Gun Grease|gunpowder_1=Basic Gunpowder Kit|weaponparts_box_1=Weapon Parts
earrings_3=SUGI Earrings|watch_1=PEGIUET Watch|necklace_5=CHIPARDI Necklace|jewelry_pouch_1=Costume Jewelry
vial_1=Vial With Supplements|vial_3=Vial With Vaccine|pharma_tools_6=Ophthalmoscope|pharma_pack_1=Medications
electronics_box_1=Electronics|laptop_1=AIR-P Laptop|phone_1=G-FLOW Smartphone|headphones_1=AIRHEADS Headphones
alcohol_7=Fine Wine Bottle|alcohol_3=Diamond Breeze Bottle|alcohol_9=Omega Bottle
car_device_2=Cheap Car Stereo|car_device_1=Affordable Dashcam|car_trinket_1=Hanging Dice
burner_1=Camping Stove|lighter_1=Snap-Snap Lighter|equip_carbine_2=Steel Carabiner
weapon_trinket_1=Gyroscope|weapon_trinket_4=Modern Compass|blade_1=Imperial Collectible Knife
earrings_4=MAFFI Earrings|ring_1=ALON GIA Ring|necklace_1=ALON GIA Necklace
pharma_tools_1=Thermometer|vial_7=Vial With Illegal Drug|condoms_1=Burex Condoms
console_1=Key-Ten-Do Console|headphones_2=MS MIC Headphones|phone_2=D-MAX Smartphone
toy_3=CollectiToy #3 Figure|cigar_2=Old Huba Cigars|poker_cards_2=Mystic Card Chronicles Deck
alcohol_6=Eclipse Bottle|watch_6=PENARAI Watch|necklace_4=REFIER Necklace
blade_4=Cyber Collectible Knife|gunpowder_2=Standard Gunpowder Kit|equip_carbine_3=Reinforced Carabiner
car_parts_5=Steering Wheel|car_device_3=Dashcam|laptop_3=HUBRID Laptop
antique_1=Deity Statue|vial_2=Vial With Liquid|pharma_tools_3=Glucometer
console_3=ZTX Console|headphones_3=DS MAX Headphones|ring_5=MAFFI Ring
comics_3=DIGITAL SOUL Comic Book|perfume_4=LACROCAS Perfume|condoms_3=Zipit Condoms
car_trinket_3=Car Perfume|car_trinket_4=Racer Keychain
alcohol_10=Old Pocket Bottle|equipment_10=Premium Multitool|lighter_3=RedOlive Lighter
weapon_cleaning_2=Professional Gun Cleaning Kit|gun_grease_2=Professional Gun Grease|weapon_trinket_2=Ballistic Chronograph
blade_5=Nightfall Collectible Knife|lighter_5=SkyDragon Lighter|perfume_5=DUCHEE Perfume
laptop_4=PD STATION Laptop|car_trinket_5=Pit Bull Bobblehead|ring_6=PRIDE Ring
burner_3=High-precision Stove|poker_cards_5=Joker's Choice Deck|gunpowder_3=Refined Gunpowder Kit
car_parts_8=Premium Car Compressor|phone_5=Tuver Phone|equipment_7=Modern Tactical Binoculars
alcohol_12=Krystal Authority Bottle|watch_5=POLEX Watch|condoms_5=Playgirl Condoms
headphones_5=Beat Head Headphones|equip_carbine_4=Tactical Carabiner|weapon_trinket_3=Drone Controller
comics_5=MASK Comic Book|necklace_6=PENARAI Necklace|car_parts_1=Royal Motors Emblem
journal_5=OPALINE Magazine|earrings_2=AMINA Earrings|vial_5=Cosmetic Ampule
pharma_tools_5=Dental Loupes|gun_grease_3=Synthetic Gun Grease|equipment_11=Collectible Multitool
toy_5=CollectiToy x TA|car_device_5=Premium Dashcam|baseball_card_1=Eason McKinley Card
"""
DOSYA = {ad: kod for kod, ad in (p.split("=") for s in _HAM.split("\n") if s for p in s.split("|"))}
