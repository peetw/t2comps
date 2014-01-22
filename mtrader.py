import os
import ordermgr
import time
import random

# Check local time is ok compared to EVE server time
def is_time_ok():
	utc_time = time.strftime("%H:%M", time.gmtime())
	if utc_time >= '09:45' and utc_time <= '11:30':
		return False
	else:
 		return True

# Main EVE directory
EVE_ROOT = os.path.join('D:', os.sep, 'Games', 'EVE')
# EVE_ROOT = os.path.join('C:', os.sep, 'Peet', 'Games', 'EVE')

# API details
CHAR_NAME = 'Vilke Avada'
CORP_KEY_ID = 2992636
CORP_VCODE = 'vdGjWtrSCxhqCk9HENIz6ra4jqF7wtGi0Zh9jwPBrtuZtzzsD0beOeVZbSTUkH5O'

# Initialize order manager
ordermgr = ordermgr.MarketOrders(EVE_ROOT, CHAR_NAME, CORP_KEY_ID, CORP_VCODE)

# Loop until all orders completed or 09:45 UTC
while ordermgr.active_orders and is_time_ok():
	for order in list(ordermgr.active_orders):
		if time.time() >= order.nextCheck:
			min_price = ordermgr.getMinPrice(order)
			if min_price and min_price < order.price:
				if ordermgr.findOrder(order):
					new_price = min_price - random.randrange(1,5)/100.0
					ordermgr.updateOrder(order, new_price)
				else:
					ordermgr.removeOrder(order)
			elif min_price and min_price > order.price:
				ordermgr.removeOrder(order)
			elif min_price:
				order.nextCheck = time.time() + (5*60)
	ordermgr.sleepUntilNextCheck()
