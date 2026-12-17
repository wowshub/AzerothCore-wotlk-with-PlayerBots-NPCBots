-- acore_characters. Old witch hunter code refuses a non-zero spec; run this when going back.
UPDATE reborn_wh_t2_state SET spec=0 WHERE spec<>0;
