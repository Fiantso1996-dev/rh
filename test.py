import customtkinter
import random

# Définir le thème et l'apparence de l'interface
customtkinter.set_appearance_mode("System")  # Modes: "System", "Dark", "Light"
customtkinter.set_default_color_theme("blue") # Thèmes: "blue", "green", "dark-blue"

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        # Configuration de la fenêtre principale
        self.title("Jeu de Pierre, Papier, Ciseaux")
        self.geometry("500x400")

        # Variables de l'application
        self.player_score = 0
        self.computer_score = 0
        self.choices = ["Pierre", "Papier", "Ciseaux"]

        # Créer les widgets de l'interface
        self.create_widgets()

    def create_widgets(self):
        # Cadre principal pour contenir les autres widgets
        self.main_frame = customtkinter.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Titre du jeu
        self.title_label = customtkinter.CTkLabel(self.main_frame, text="Pierre, Papier, Ciseaux", font=customtkinter.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=10)

        # Cadre pour les scores
        self.score_frame = customtkinter.CTkFrame(self.main_frame)
        self.score_frame.pack(pady=10, padx=10, fill="x")

        self.player_score_label = customtkinter.CTkLabel(self.score_frame, text=f"Joueur: {self.player_score}", font=customtkinter.CTkFont(size=18))
        self.player_score_label.pack(side="left", padx=20)
        
        self.computer_score_label = customtkinter.CTkLabel(self.score_frame, text=f"Ordinateur: {self.computer_score}", font=customtkinter.CTkFont(size=18))
        self.computer_score_label.pack(side="right", padx=20)

        # Message de résultat
        self.result_label = customtkinter.CTkLabel(self.main_frame, text="Faites votre choix !", font=customtkinter.CTkFont(size=16))
        self.result_label.pack(pady=20)

        # Cadre pour les boutons de choix
        self.choice_frame = customtkinter.CTkFrame(self.main_frame)
        self.choice_frame.pack(pady=10)

        # Créer un bouton pour chaque choix
        for choice in self.choices:
            btn = customtkinter.CTkButton(self.choice_frame, text=choice, command=lambda c=choice: self.play_round(c))
            btn.pack(side="left", padx=10)

        # Bouton pour réinitialiser le jeu
        self.reset_button = customtkinter.CTkButton(self.main_frame, text="Réinitialiser le jeu", command=self.reset_game, fg_color="red", hover_color="darkred")
        self.reset_button.pack(pady=20)

    def play_round(self, player_choice):
        """Logique du jeu pour une manche"""
        computer_choice = random.choice(self.choices)
        result = ""

        # Logique de victoire
        if player_choice == computer_choice:
            result = "Égalité !"
        elif (player_choice == "Pierre" and computer_choice == "Ciseaux") or \
             (player_choice == "Ciseaux" and computer_choice == "Papier") or \
             (player_choice == "Papier" and computer_choice == "Pierre"):
            self.player_score += 1
            result = "Vous avez gagné !"
        else:
            self.computer_score += 1
            result = "Vous avez perdu !"

        # Mettre à jour les labels de l'interface
        self.result_label.configure(text=f"Vous avez choisi {player_choice}, l'ordinateur a choisi {computer_choice}. {result}")
        self.player_score_label.configure(text=f"Joueur: {self.player_score}")
        self.computer_score_label.configure(text=f"Ordinateur: {self.computer_score}")

    def reset_game(self):
        """Réinitialise les scores et l'affichage"""
        self.player_score = 0
        self.computer_score = 0
        self.player_score_label.configure(text=f"Joueur: {self.player_score}")
        self.computer_score_label.configure(text=f"Ordinateur: {self.computer_score}")
        self.result_label.configure(text="Jeu réinitialisé. Faites votre choix !")

# Lancer l'application
if __name__ == "__main__":
    app = App()
    app.mainloop()