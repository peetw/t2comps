import win32api
import win32con
import win32clipboard
import time

# Coords for EVE and general offset for menus / UI elements
coords = {}
coords['eve'] = (300, 550)
coords['offset'] = (20, 10)

# Coords for checking market using browser
coords['input'] = (300, 196)

# Coords for finding current order
coords['my_orders'] = (750, 280)
coords['item_name'] = (545, 65)

# Coords for updating current order
coords['price'] = (600, 150)


def mouse_mv(x, y):
	win32api.SetCursorPos((x-2, y-2))
	time.sleep(1)
	win32api.SetCursorPos((x, y))
	time.sleep(0.25)

def click_left(x, y):
	mouse_mv(x, y)
	win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
	win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
	time.sleep(0.25)
	
def click_right(x, y):
	mouse_mv(x, y)
	win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTDOWN, x, y, 0, 0)
	win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTUP, x, y, 0, 0)
	time.sleep(0.25)

def type(text):
	for char in str(text):
		if char.isupper():
			win32api.keybd_event(win32con.VK_LSHIFT, 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, win32con.KEYEVENTF_KEYUP, 0)
			win32api.keybd_event(win32con.VK_LSHIFT, 0, win32con.KEYEVENTF_KEYUP, 0)
		else:
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)

def copy():
	win32api.keybd_event(win32con.VK_LCONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('c', 0), 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('c', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_LCONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)
	
def paste():
	win32api.keybd_event(win32con.VK_LCONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('v', 0), 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('v', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_LCONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)
	
def enter():
	win32api.keybd_event(win32con.VK_RETURN, 0, 0, 0)
	win32api.keybd_event(win32con.VK_RETURN, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)

def delete_all():
	win32api.keybd_event(win32con.VK_LCONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('a', 0), 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('a', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_LCONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_DELETE, 0, 0, 0)
	win32api.keybd_event(win32con.VK_DELETE, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)

def set_clipboard(text):
	win32clipboard.OpenClipboard()
	win32clipboard.EmptyClipboard()
	win32clipboard.SetClipboardText(str(text))
	win32clipboard.CloseClipboard()

def get_clipboard():
	win32clipboard.OpenClipboard()
	data = win32clipboard.GetClipboardData()
	win32clipboard.CloseClipboard()
	return data
