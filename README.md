# AI Dataset Inspector
## How to Run
python project.py
## How to Test
pytest test_project.py
#### Video Demo: `<URL HERE>`
#### Description:
AI Dataset Inspector is a small command-line tool written in Python that 
helps you quickly assess the state of a folder containing images. The project was created as the final
project for CS50's Introduction to Programming with Python course and is focused on the task of
preparing datasets for machine learning.

The user runs the `project.py` program, enters the path to the directory, and the program 
automatically finds all files with common image extensions 
(`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`). The inspector then checks each file:
whether it exists, has the correct extension, and is not empty. Based on this information, 
it divides the files into “valid” and “invalid.”

Separately, the tool searches for duplicate files. To do this, it calculates the SHA-256 hash for
each image and groups files with identical hashes. This allows you to quickly
detect duplicate images in a large dataset.

The analysis results are displayed in a text report: the total number of files found,
the number of valid and invalid images, a list of the first few problematic files, and
a list of duplicate groups. This report helps you understand how “clean” the dataset is,
whether it contains damaged files, and how many redundant image copies can be deleted.

