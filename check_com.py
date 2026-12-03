import win32com.client
import sys

try:
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    print("PowerPoint COM is accessible!")
    ppt.Quit()
except Exception as e:
    print("Error:", e)
