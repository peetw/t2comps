import time
import macro
import ConfigParser
import tabulate

# Macro function to install jobs
def install(item, num_runs):
	# Initialize count if required
	if not hasattr(install, 'count'):
		install.count = 0
	else:
		install.count += 1
	
	# Set focus to EVE window
	macro.mouse_left_click(config.getint('eve', 'x'), config.getint('eve', 'y'))
	
	# Select BPO and open manufacturing dialogue
	macro.mouse_left_click(config.getint('filter', 'x'), config.getint('filter', 'y'))
	macro.kb_delete_all()
	macro.clipboard_set(item)
	macro.kb_paste()
	macro.mouse_right_click(config.getint('bpo', 'x'), config.getint('bpo', 'y'))
	macro.mouse_left_click(config.getint('bpo', 'x') + 30, config.getint('bpo', 'y') + 170)
	
	# Select array slot to use
	macro.mouse_left_click(config.getint('installation', 'x'), config.getint('installation', 'y'))
	if not install.count:
		macro.mouse_left_click(config.getint('range', 'x'), config.getint('range', 'y'))
		macro.mouse_left_click(config.getint('range', 'x'), config.getint('range', 'y') + 60)	# Solar system
	macro.mouse_left_click(config.getint('range', 'x'), config.getint('range', 'y') + 40 + (array_num-1)*20)	# Array
	macro.mouse_left_click(config.getint('range', 'x'), config.getint('range', 'y') + 330)	# Slot
	macro.kb_enter()
	
	# Enter number of runs to produce
	macro.mouse_left_click(config.getint('runs', 'x'), config.getint('runs', 'y'))
	macro.kb_delete_all()
	macro.clipboard_set(num_runs)
	macro.kb_paste()
	macro.kb_enter()
	
	# Wait for left alt button to be pressed before accepting quote
	macro.kb_wait_left_alt()
	macro.kb_enter()
	
	# Wait for client to update	
	if not install.count:
		time.sleep(5)
	else:
		time.sleep(3)


# Read in EVE UI co-ordinates from config file
config = ConfigParser.ConfigParser()
config.readfp(open('config.ini'))

# Read in items to be produced from file
items = {}
with open('build.dat', 'r') as f:
	for line in f:
		line = line.rstrip().split('\t')
		item = line[0]
		num_runs = int(line[1].replace(',', ''))
		if num_runs and item == 'Ion Thruster':
			print "Warning: Ion Thruster jobs cannot be installed automatically"
		elif num_runs:
			items[item] = num_runs

# Print items to be produced
table = []
for item, num_runs in sorted(items.iteritems()):
	table.append([item, num_runs])
print "\n", tabulate.tabulate(table, headers=['Item', 'Quantity']), "\n\n"

# Ask for array number
while True:
	try:
		array_num = int(raw_input("Enter the array number: "))
		break
	except ValueError:
		print "Error: Number was not an integer"

# Make sure corp hangar is open
raw_input("Press enter to continue (make sure corp hangar is open) ")

# Loop through the items and install jobs
print
for item, num_runs in sorted(items.iteritems()):
	print "Installing %s..." % item
	install(item, num_runs)

# Wait for user before quitting	
raw_input("\nPress enter to quit ")
