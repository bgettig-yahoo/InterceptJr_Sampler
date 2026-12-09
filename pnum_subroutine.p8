<<<<<<< HEAD
/
/ PNUM SUBROUTINE 
/ PAGE 24
/ 12/06/2026
/

CALL=4056
RETURN=5461
TYPE=6071
PNUM=6076

START=200

*START
COUNT,  CLA         / set count to Zero
        DCA X       / count stored in X
LOOP,   TAD X       / get count
        CALL
        PNUM        / print it and space 
        TAD ASTRSK
        CALL
        TYPE        / print asterisk
        ISZ X       / increment count
        JMP LOOP    / repeat loop 
        RETURN      / return 
ASTRSK, 252         / ASCII for asterisk 
X,      0           / count stored here,
                    / this must be a RAM
                    / location (all other
                    / can be ROM)
*7776
        COUNT
        JMP I .-1
$
=======
/
/ PNUM SUBROUTINE 
/ PAGE 24
/ 12/06/2026
/

CALL=4056
RETURN=5461
TYPE=6071
PNUM=6076

START=200

*START
COUNT,  CLA         / set count to Zero
        DCA X       / count stored in X
LOOP,   TAD X       / get count
        CALL
        PNUM        / print it and space 
        TAD ASTRSK
        CALL
        TYPE        / print asterisk
        ISZ X       / increment count
        JMP LOOP    / repeat loop 
        RETURN      / return 
ASTRSK, 252         / ASCII for asterisk 
X,      0           / count stored here,
                    / this must be a RAM
                    / location (all other
                    / can be ROM)
*7776
        COUNT
        JMP I .-1
$
>>>>>>> 439d3f4f93d93196fed56186b227f8a1f6b72e0a
