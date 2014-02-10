# Std library
import os
import shutil
import datetime
# Third party
from reverence import blue


# Main EVE directory and various constants
EVE_ROOT = os.path.join('C:', os.sep, 'Peet', 'Games', 'EVE')
OUT_FILE = os.path.join('D:', os.sep, 'Games', 'EVE_Tools', 'Spreadsheets', 'T2_Comp_Data', 'prices.html')
THE_FORGE_ID = 10000002L
JITA_STATION_ID = 60003760

# Materials
materials = {}
materials[16670] = 'Crystalline_Carbonide'
materials[17317] = 'Fermionic_Condensates'
materials[16673] = 'Fernite_Carbide'
materials[16683] = 'Ferrogel'
materials[16679] = 'Fullerides'
materials[16682] = 'Hypersynaptic_Fibers'
materials[16681] = 'Nanotransistors'
materials[16680] = 'Phenolic_Composites'
materials[16678] = 'Sylramic_Fibers'
materials[16671] = 'Titanium_Carbide'
materials[16672] = 'Tungsten_Carbide'
materials[33359] = 'Photonic_Metamaterials'
materials[33362] = 'Nonlinear_Metamaterials'
materials[33360] = 'Terahertz_Metamaterials'
materials[33361] = 'Plasmonic_Metamaterials'

# Amarr components
amarr = {}
amarr[11549] = 'Antimatter_Reactor_Unit'
amarr[11694] = 'EM_Pulse_Generator'
amarr[11532] = 'Fusion_Thruster'
amarr[11689] = 'Laser_Focusing_Crystals'
amarr[11557] = 'Linear_Shield_Emitter'
amarr[11539] = 'Nanoelectrical_Microprocessor'
amarr[11537] = 'Radar_Sensor_Cluster'
amarr[11554] = 'Tesseract_Capacitor_Unit'
amarr[11543] = 'Tungsten_Carbide_Armor_Plate'

# Caldari components
caldari = {}
caldari[11534] = 'Gravimetric_Sensor_Cluster'
caldari[11693] = 'Graviton_Pulse_Generator'
caldari[11550] = 'Graviton_Reactor_Unit'
caldari[11533] = 'Magpulse_Thruster'
caldari[11540] = 'Quantum_Microprocessor'
caldari[11552] = 'Scalar_Capacitor_Unit'
caldari[11690] = 'Superconductor_Rails'
caldari[11558] = 'Sustained_Shield_Emitter'
caldari[11544] = 'Titanium_Diborite_Armor_Plate'

# Gallente components
gallente = {}
gallente[11545] = 'Crystalline_Carbonide_Armor_Plate'
gallente[11547] = 'Fusion_Reactor_Unit'
gallente[11531] = 'Ion_Thruster'
gallente[11535] = 'Magnetometric_Sensor_Cluster'
gallente[11553] = 'Oscillator_Capacitor_Unit'
gallente[11688] = 'Particle_Accelerator_Unit'
gallente[11541] = 'Photon_Microprocessor'
gallente[11695] = 'Plasma_Pulse_Generator'
gallente[11556] = 'Pulse_Shield_Emitter'

# Minmatar components
minmatar = {}
minmatar[11555] = 'Deflection_Shield_Emitter'
minmatar[11551] = 'Electrolytic_Capacitor_Unit'
minmatar[11542] = 'Fernite_Carbide_Composite_Armor_Plate'
minmatar[11536] = 'Ladar_Sensor_Cluster'
minmatar[11538] = 'Nanomechanical_Microprocessor'
minmatar[11692] = 'Nuclear_Pulse_Generator'
minmatar[11548] = 'Nuclear_Reactor_Unit'
minmatar[11530] = 'Plasma_Thruster'
minmatar[11691] = 'Thermonuclear_Trigger_Unit'


# Initialize Reverence bulkdata and cache managers
eve = blue.EVE(EVE_ROOT)
configmgr = eve.getconfigmgr()
cachemgr = eve.getcachemgr()

# Scrape cache to get minimum sell price for each item and output to file
def getMinPrices(items, name):
	# Notify
	print "Processing %s" % name
	
	# Output HTML table header
	f.write('<table>')
	f.write('<tr><th>%s</th><th>Min Sell</th></tr>' % name)
	
	for typeID in sorted(items, key=items.get):
		# Cache file key for pickling
		key = ('marketProxy', 'GetOrders', THE_FORGE_ID, typeID)

		# Parse cache file
		if cachemgr.FindCacheFile(key):
			price = []
			obj = cachemgr.LoadCachedMethodCall(key)
			for entry in obj['lret'][0]:	# lret[0] contains sell orders, lret[1] contains buy orders
				if entry['stationID'] == JITA_STATION_ID:
					price.append(entry['price'])
			if price:
				price = min(price)
			else:
				print "\tCould not find price for: %s" % items[typeID]

		# Output data
		f.write('<tr><td>%s</td><td>%.2f</td></tr>' % (items[typeID], price))
		
	# Ouput HTML table footer
	f.write('</table>')

# Create output file with HTML header and footers and run cache scraper
f = open(OUT_FILE, 'w')
f.write('<html>')
f.write('<body>')
getMinPrices(materials, 'Materials')
getMinPrices(amarr, 'Amarr Components')
getMinPrices(caldari, 'Caldari Components')
getMinPrices(gallente, 'Gallente Components')
getMinPrices(minmatar, 'Minmatar Components')
f.write('</body>')
f.write('</html>')
f.close()

# Make copy of file
dest = OUT_FILE.replace('.html', '_%s.html' % datetime.datetime.now().strftime("%Y-%m-%d_%H-%M"))
shutil.copyfile(OUT_FILE, dest)
