import win32api
import win32con
import win32clipboard
import time

# TODO
#	- Convert to ctypes so that BlockInput may be used


# Mouse functions
def mouse_mv(x, y):
	win32api.SetCursorPos((x-2, y-2))
	time.sleep(1)
	win32api.SetCursorPos((x, y))
	time.sleep(0.25)

def mouse_left_click(x = None, y = None):
	if x and y:
		mouse_mv(x, y)
	else:
		x, y = win32api.GetCursorPos()
	win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
	win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
	time.sleep(0.25)
	
def mouse_right_click(x = None, y = None):
	if x and y:
		mouse_mv(x, y)
	else:
		x, y = win32api.GetCursorPos()
	win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTDOWN, x, y, 0, 0)
	win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTUP, x, y, 0, 0)
	time.sleep(0.25)


# Keyboard functions
def kb_type(text):
	for char in str(text):
		if char.isupper():
			win32api.keybd_event(win32con.VK_SHIFT, 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, win32con.KEYEVENTF_KEYUP, 0)
			win32api.keybd_event(win32con.VK_SHIFT, 0, win32con.KEYEVENTF_KEYUP, 0)
		else:
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, 0, 0)
			win32api.keybd_event(win32api.VkKeyScanEx(char, 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)

def kb_up():
	win32api.keybd_event(win32con.VK_UP, 0, 0, 0)
	win32api.keybd_event(win32con.VK_UP, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)

def kb_down():
	win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
	win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)

def kb_copy():
	win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('c', 0), 0, 0, 0)
	time.sleep(0.25)
	win32api.keybd_event(win32api.VkKeyScanEx('c', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)
	
def kb_paste():
	win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('v', 0), 0, 0, 0)
	time.sleep(0.25)
	win32api.keybd_event(win32api.VkKeyScanEx('v', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)
	
def kb_enter():
	win32api.keybd_event(win32con.VK_RETURN, 0, 0, 0)
	win32api.keybd_event(win32con.VK_RETURN, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.5)

def kb_delete_all():
	win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
	win32api.keybd_event(win32api.VkKeyScanEx('a', 0), 0, 0, 0)
	time.sleep(0.25)
	win32api.keybd_event(win32api.VkKeyScanEx('a', 0), 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
	win32api.keybd_event(win32con.VK_DELETE, 0, 0, 0)
	win32api.keybd_event(win32con.VK_DELETE, 0, win32con.KEYEVENTF_KEYUP, 0)
	time.sleep(0.25)


# Clipboard functions
def clipboard_set(text):
	win32clipboard.OpenClipboard()
	win32clipboard.EmptyClipboard()
	win32clipboard.SetClipboardText(str(text))
	win32clipboard.CloseClipboard()

def clipboard_get():
	win32clipboard.OpenClipboard()
	data = None
	if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
		data = win32clipboard.GetClipboardData()
	win32clipboard.CloseClipboard()
	return data

def clipboard_clr():
	win32clipboard.OpenClipboard()
	win32clipboard.EmptyClipboard()
	win32clipboard.CloseClipboard()
