import ConfigParser
from reverence import blue
import re
import time
import random
import tabulate
import macro


class Order(object):
	def __init__(self, type_name, quantity, price, station, region, expiry, coords, configmgr, cachemgr):
		# Data obtained from the EVE client
		self.type_name = type_name
		self.quantity = quantity
		self.price = price
		self.station = station
		self.region = region
		self.expiry = expiry
		
		# EVE UI coordinates
		self._coords = coords

		# Reverence cache managers
		self._configmgr = configmgr
		self._cachemgr = cachemgr

		# Hash to identify orders
		self.hash = hash((type_name, quantity['entered'], station))
		
		# Derived data and other variables
		self.issued = self._getIssuedTime()
		self.next_check = self._getNextCheck()
		self.past_last_order = False
		self.new_price = price
		self.x = 0 
		self.y = 0

	def _getIssuedTime(self):
		t = int(time.time())
		t -= (89 - self.expiry['days']) * 24*60*60
		t -= (23 - self.expiry['hours']) * 60*60
		t -= (59 - self.expiry['mins']) * 60
		t -= (60 - self.expiry['secs'])
		return t

	def _getNextCheck(self):
		t = int(time.time())
		diff = t - self.issued
		if diff < 5*60:
			return t + (5*60 - diff)
		else:
			return t

	def isPastLastOrder(self):
		return self.past_last_order

	def isModifiable(self):
		# Assumes 90 day orders
		if self.expiry['days'] < 89 or self.expiry['hours'] < 23 or self.expiry['mins'] < 55:
			return True
		else:
			return False

	def needsUpdating(self):
		# Check in-game market (9.75 sec)
 		macro.mouse_right_click(self.x, self.y)
 		macro.mouse_left_click(self.x + self._coords.getint('offset', 'x'), self.y + self._coords.getint('offset', 'y'))
 		macro.mouse_left_click(self._coords.getint('view_market', 'x'), self._coords.getint('view_market', 'y'))
 		time.sleep(5)
		
		# Get typeIDs and create key for cache access
		type_id = self._configmgr.invtypes.IndexedBy("typeName").Get(self.type_name).typeID
		station_id = self._configmgr.stations.IndexedBy("stationName").Get(self.station).stationID
		region_id = long(self._configmgr.regions.IndexedBy("regionName").Get(self.region).regionID)
		key = ('marketProxy', 'GetOrders', region_id, type_id)
		
		# Parse cachefile and get min sell price in same station as order
		if self._cachemgr.FindCacheFile(key):
			price = []
			obj = self._cachemgr.LoadCachedMethodCall(key)
			for entry in obj['lret'][0]:	# lret[0] contains sell orders, lret[1] contains buy orders
				if entry['stationID'] == station_id:
					price.append(entry['price'])
			if price:
				min_price = min(price)
				if min_price < self.price:
					self.new_price = min_price - random.randrange(1,5)/100.0
					return True
		return False

	def update(self):
		# Update price in-game (5.5 sec)
		macro.mouse_left_click(self._coords.getint('eve', 'x'), self._coords.getint('eve', 'y'))
		macro.mouse_left_click(self._coords.getint('price', 'x'), self._coords.getint('price', 'y'))
		macro.kb_delete_all()
		macro.clipboard_set(self.new_price)
		macro.kb_paste()
		macro.kb_enter()
		macro.kb_enter()
		
		# Update order info
		self.price = self.new_price
		self.issued = int(time.time())
		self.next_check = self.issued + (5*60)


class OrderManager(object):
	def __init__(self, eve_root, config_file = "config.ini"):
		# Read in configuration file
		self._coords = ConfigParser.RawConfigParser().read(config_file)
		
		# Initialize Reverence cache managers
		self._eve = blue.EVE(eve_root)
		self._configmgr = self._eve.getconfigmgr()
		self._cachemgr = self._eve.getcachemgr()
		
		# Initialize order list
		self._orders = []

	def _parseQuantity(self, str):
		q = {}
		q['entered'] = int(re.search('/([0-9]+)', str).group(1))
		q['remaining'] = int(re.search('([0-9]+)/', str).group(1))
		return q

	def _parseExpiry(self, str):
		t = {}
		t['days'] = int(re.search('([0-9]+)d', str).group(1))
		t['hours'] = int(re.search('([0-9]+)h', str).group(1))
		t['mins'] = int(re.search('([0-9]+)m', str).group(1))
		t['secs'] = int(re.search('([0-9]+)s', str).group(1))
		return t

	def _parseRow(self, row = None):
		if row:
			row_split = row.split('\t')
			if len(row_split) == 6:
				type_name = row_split[0]
				quantity = self._parseQuantity(row_split[1])
				price = float(row_split[2].split(' ')[0].replace(',', ''))
				station = row_split[3]
				region = row_split[4]
				expiry = self._parseExpiry(row_split[5])
				return Order(type_name, quantity, price, station, region, expiry, self._coords, self._configmgr, self._cachemgr)
		return None

	def getNextOrder(self):
		# Copy order row to clipboard and parse (5.25 sec)
		macro.mouse_left_click(self._coords.getint('eve', 'x'), self._coords.getint('eve', 'y'))
		macro.mouse_left_click(self._coords.getint('my_orders', 'x'), self._coords.getint('my_orders', 'y'))
		macro.mouse_left_click(self._coords.getint('my_orders', 'x'), self._coords.getint('my_orders', 'y') + (self.numOrders()*2 + 4)*self._coords.getint('offset', 'y'))
		if self.numOrders():
			macro.kb_up()
			macro.kb_down()
		macro.clipboard_clr()
		macro.kb_copy()
		row = macro.clipboard_get()
		order = self._parseRow(row)
		
		# Add order to list of active orders
		if order:
			order.x = self._coords.getint('my_orders', 'x')
			order.y = self._coords.getint('my_orders', 'y') + (self.numOrders()*2 + 4)*self._coords.getint('offset', 'y')
			self._orders.append(order)
			# Check if same order as previous one (i.e. end of active orders)
			if self.numOrders() > 1 and self._orders[self.numOrders()-2].hash == order.hash:
				order.past_last_order = True
			return order
		else:
			return None

	def numOrders(self):
		return len(self._orders)

	def printOrders(self):
		# Populate table data
		del self._orders[-1]
		table = []
		hashes = []
		for order in self._orders:
			key = hash((order.type_name, order.quantity['entered'], order.price, order.station))
			if not key in hashes:
				hashes.append(key)
				table.append([order.type_name, order.quantity['remaining'], order.price, order.station, time.ctime(order.issued)])
		
		# Output table data in pretty format
		print "Active market orders (%s):\n" % time.ctime()
		print tabulate.tabulate(table, headers=["Item", "Quantity", "Price", "Station", "Issued"]), "\n\n"

	def sleepUntilNextCheck(self):
		# Get list of next check times
		next_check = []
		for order in self._orders:
			next_check.append(order.next_check)
		
		# Calculate time to sleep until next order is modifiable again
		diff = min(next_check) - int(time.time())
		if diff > 0:
			time.sleep(diff)
		
		# Reset list of active orders
		self._orders = []
