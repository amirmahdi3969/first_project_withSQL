"""Run part: shows the menu and calls the functions."""
import functions

MENU = {
    "1": ("Student list", functions.show_students),
    "2": ("Add student score", functions.add_student),
    "3": ("Class analysis", functions.analyze_class),
    "4": ("Delete student", functions.delete_student),
    "5": ("Number duel (game)", functions.guess_number),
    "6": ("Edit photo", functions.photo_menu),
    "7": ("Convert PDF / Word", functions.convert_menu),
    "8": ("Show / search students (database)", functions.show_db_students),
    "9": ("Add student (database)", functions.add_db_student),
    "10": ("Edit student (database)", functions.edit_db_student),
    "11": ("Delete student (database)", functions.delete_db_student),
}


def main():
    while True:
        print("\n" + "=" * 35)
        print("Score Management Menu")
        print("=" * 35)
        for key, (title, _) in MENU.items():
            print(f"{key}. {title}")
        print("12. Save report and exit")
        print("=" * 35)

        choice = input("Please choose (1-12): ").strip()
        if choice == "12":
            functions.save_report()
            print("Goodbye!")
            break
        if choice in MENU:
            _, action = MENU[choice]
            action()
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
