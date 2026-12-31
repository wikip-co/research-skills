---------------------- MODULE UnlinkPath ----------------------
VARIABLES stage, ownedLink, checked
vars == <<stage, ownedLink, checked>>
Init == /\ stage = "start" /\ ownedLink \in BOOLEAN /\ checked = FALSE
Gate == /\ stage = "start"
        /\ stage' = IF ownedLink THEN "yes" ELSE "no"
        /\ UNCHANGED <<ownedLink, checked>>
Work == /\ stage = "yes" /\ stage' = "work"
        /\ UNCHANGED <<ownedLink, checked>>
Check == /\ stage = "work" /\ stage' = "check"
         /\ checked' \in BOOLEAN /\ UNCHANGED ownedLink
Finish == /\ stage = "check"
          /\ stage' = IF checked THEN "done" ELSE "failed"
          /\ UNCHANGED <<ownedLink, checked>>
Stop == /\ stage \in {"done", "no", "failed"} /\ UNCHANGED vars
LinkChanged == /\ stage = "work" /\ stage' = "no"
        /\ checked' = FALSE /\ UNCHANGED ownedLink
Next == LinkChanged \/ Gate \/ Work \/ Check \/ Finish \/ Stop
Prerequisite == stage \in {"yes", "work", "check", "done"} => ownedLink
Completion == stage = "done" => (ownedLink /\ checked)
NoFalseSuccess == stage = "failed" => ~checked
========================================================================
