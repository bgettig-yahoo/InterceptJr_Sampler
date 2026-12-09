<<<<<<< HEAD
#
# 11/26/2026 - run the macro8x compiler
#

# remove files from previous compilations
remove-item .\ODT-F_VERSION_3_ROM.bin
remove-item .\ODT-F_VERSION_3_ROM.rim
remove-item .\ODT-F_VERSION_3_ROM.lst
remove-item .\ODT-F_VERSION_3_ROM.err
remove-item .\rim_2_octal.txt

# first compile into the "RIM" file, then compile the LST and BIN files
.\macro8x.exe -r .\ODT-F_VERSION_3_ROM.p8
.\macro8x.exe -dx .\ODT-F_VERSION_3_ROM.p8

# read the "RIM" file into a text file for the simulator
python3 rim_parser.py > rim_2_octal.txt

dir 

# sampler_simulator reads the rim_2_octal.txt as the ROM programming
python3 sampler_simulator.py

=======
#
# 11/26/2026 - run the macro8x compiler
#

# remove files from previous compilations
remove-item .\ODT-F_VERSION_3_ROM.bin
remove-item .\ODT-F_VERSION_3_ROM.rim
remove-item .\ODT-F_VERSION_3_ROM.lst
remove-item .\ODT-F_VERSION_3_ROM.err
remove-item .\rim_2_octal.txt

# first compile into the "RIM" file, then compile the LST and BIN files
.\macro8x.exe -r .\ODT-F_VERSION_3_ROM.p8
.\macro8x.exe -dx .\ODT-F_VERSION_3_ROM.p8

# read the "RIM" file into a text file for the simulator
python3 rim_parser.py > rim_2_octal.txt

dir 

# sampler_simulator reads the rim_2_octal.txt as the ROM programming
python3 sampler_simulator.py

>>>>>>> 439d3f4f93d93196fed56186b227f8a1f6b72e0a
