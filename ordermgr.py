from reverence import blue
import eveapi
import apicacher
import time
import tabulate
import mousekey

THE_FORGE_ID = 10000002L
JITA_STATION_ID = 60003760

class Order(object):
	def __init__(self, typeID, volRemaining, price, issued, configmgr):
		self.typeID = typeID
		self.volRemaining = volRemaining
		self.price = price
		self.issued = issued
		self.nextCheck = issued
		self.typeName = configmgr.invtypes.Get(self.typeID).name
		self.key = ('marketProxy', 'GetOrders', THE_FORGE_ID, self.typeID)
		self.api = "Yes"

class MarketOrders(object):
	def __init__(self, eve_root, char_name, key_id, vcode):
		# Initialize Reverence EVE cache managers
		self._eve = blue.EVE(eve_root)
		self._configmgr = self._eve.getconfigmgr()
		self._cachemgr = self._eve.getcachemgr()

		# Initialize corp API handler
		api_cache_handler = apicacher.CacheHandler(debug=False)
		cached_api = eveapi.EVEAPIConnection(cacheHandler=api_cache_handler)
		self._char_id = cached_api.eve.CharacterID(names=char_name).characters[0].characterID
		self._corp_api = cached_api.auth(keyID=key_id, vCode=vcode).corporation(self._char_id)
		
		# Get active corp market orders
		self.active_orders = self.getActiveOrders()

		# If no active orders, wait for an hour and re-check
		if not self.active_orders:
			time.sleep(60*60)
			self.active_orders = self.getActiveOrders()
		
		# Output list of active corp market orders
		self.printActiveOrders()
	
	def getActiveOrders(self):
		# Retrieve corp market orders from EVE API
		orders = self._corp_api.MarketOrders().orders

		# Parse API result and return active orders
		active_orders = []
		for orderState, charID, stationID, typeID, volRemaining, price, issued in orders.Select('orderState', 'charID', 'stationID', 'typeID', 'volRemaining', 'price', 'issued'):
			if orderState == 0 and charID == self._char_id and stationID == JITA_STATION_ID:
				active_orders.append(Order(typeID, volRemaining, price, issued, self._configmgr))
		return active_orders
	
	def printActiveOrders(self):
		print "Active market orders (%s):\n" % time.ctime()
		if not self.active_orders:
			print "No active orders"
		else:
			table = []
			for order in self.active_orders:
				table.append([order.typeName, order.volRemaining, order.price, time.ctime(order.issued), order.api])
			print tabulate.tabulate(table, headers=["Item", "Quantity", "Price", "Issued", "API"]), "\n\n"

	def getMinPrice(self, order):
		# Check in-game market (9 sec)
		mousekey.click_left(mousekey.coords['eve'][0], mousekey.coords['eve'][1])
		mousekey.click_left(mousekey.coords['input'][0], mousekey.coords['input'][1])
		mousekey.type(order.typeID)
		mousekey.enter()
		time.sleep(5)
		
		# Parse cachefile and return min sell price in Jita 4-4
		if self._cachemgr.FindCacheFile(order.key):
			price = []
			obj = self._cachemgr.LoadCachedMethodCall(order.key)
			for entry in obj['lret'][0]:	# lret[0] contains sell orders, lret[1] contains buy orders
				if entry['stationID'] == JITA_STATION_ID:
					price.append(entry['price'])
			if price:
				return min(price)
		return None
	
	def findOrder(self, order):
		# Open 'My Orders' tab
		mousekey.click_left(mousekey.coords['my_orders'][0], mousekey.coords['my_orders'][1])

		# Loop over all active orders and find current order
		for i in xrange(len(self.active_orders)):
			# Copy item name to clipboard in-game (9 sec)
			mousekey.click_right(mousekey.coords['my_orders'][0], mousekey.coords['my_orders'][1]+(i*2+4)*mousekey.coords['offset'][1])	# Right click next order
			mousekey.click_left(mousekey.coords['my_orders'][0]+mousekey.coords['offset'][0], mousekey.coords['my_orders'][1]+(i*2+5)*mousekey.coords['offset'][1])	# Left click 'Modify order'
			mousekey.click_right(mousekey.coords['item_name'][0], mousekey.coords['item_name'][1])	# Right click item name
			mousekey.click_left(mousekey.coords['item_name'][0]+mousekey.coords['offset'][0], mousekey.coords['item_name'][1]+mousekey.coords['offset'][1])	# Left click 'Copy'
			
			# Check if current order (3 sec)
			if mousekey.get_clipboard() == order.typeName:
				mousekey.click_right(mousekey.coords['item_name'][0], mousekey.coords['item_name'][1]+60)	# Right click quantity remaining
				mousekey.click_left(mousekey.coords['item_name'][0]+mousekey.coords['offset'][0], mousekey.coords['item_name'][1]+60+mousekey.coords['offset'][1])	# Left click 'Copy'
				order.volRemaining = mousekey.get_clipboard()
				return True
		return False
	
	def updateOrder(self, order, new_price):
		# Update price in-game (6 sec)
		mousekey.click_left(mousekey.coords['price'][0], mousekey.coords['price'][1])
		mousekey.delete_all()
		mousekey.set_clipboard(new_price)
		mousekey.click_right(mousekey.coords['price'][0], mousekey.coords['price'][1])
		mousekey.click_left(mousekey.coords['price'][0]+mousekey.coords['offset'][0], mousekey.coords['price'][1]+5*mousekey.coords['offset'][1])
		mousekey.enter()
		mousekey.enter()
		
		# Update order info
		order.price = new_price
		order.issued = time.time()
		order.nextCheck = order.issued + (5*60)
		order.api = "No"
		self.printActiveOrders()
		
	def removeOrder(self, order):
		self.active_orders.remove(order)
		self.printActiveOrders()

	def sleepUntilNextCheck(self):
		if self.active_orders:
			nextCheck = []
			for order in self.active_orders:
				nextCheck.append(order.nextCheck)
			diff = min(nextCheck) - time.time()
			if diff > 0:
				time.sleep(diff)
