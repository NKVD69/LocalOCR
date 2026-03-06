from src.orchestrator import Orchestrator
from src.ui import LocalOCRApp

def main():
    # Instantiate the high-level workflow manager
    orchestrator = Orchestrator()
    
    # Instantiate the application GUI
    app = LocalOCRApp(orchestrator)
    
    # Run the Tkinter main loop
    app.mainloop()

if __name__ == "__main__":
    main()
