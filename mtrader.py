import os
import time
import ordermgr

# Do not run program near DT (between 09:45 and 11:30 UTC) 
def time_is_ok():
	utc_time = time.strftime("%H:%M", time.gmtime())
	if utc_time >= '09:45' and utc_time <= '11:30':
		print "Market trader is quitting: Time is between 09:45 and 11:30 UTC"
		return False
	else:
		return True

# Main EVE directory
EVE_ROOT = os.path.join('D:', os.sep, 'Games', 'EVE')
EVE_ROOT = os.path.join('C:', os.sep, 'Peet', 'Games', 'EVE')

# Initialize order manager
ordermgr = ordermgr.OrderManager(EVE_ROOT)

# Loop until all orders completed or time is near DT
while time_is_ok():
	order = ordermgr.getNextOrder()

	if not order:
		if not ordermgr.numOrders():
			print "Market trader is quitting: No active orders found"
			break
	elif order.isPastLastOrder(): 
		ordermgr.printOrders()
		ordermgr.sleepUntilNextCheck()
	elif order.isModifiable() and order.needsUpdating():
		order.update()
