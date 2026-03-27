"""--------------------------------------------------------------
Author: Mfundo Tshabalala
--------------------------------------------------------------"""

# imports
import lib.GUI.GUI as GUI


def main():

    app = GUI.App()
    app.mainloop() 

# The below code is there such that if this script is imported in another script, main won't execute.
if __name__ == '__main__':
    main()
