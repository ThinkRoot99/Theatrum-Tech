<?php
/*
 * Setările SMTP pentru înștiințările formularului de propuneri.
 * Copiază acest fișier pe server ca sugestii/smtp.php (dosarul e închis vizitatorilor) și completează parola acolo.
 * Nu pune parola în git și nici în acest fișier.
 * port 465 = SSL; 587 = STARTTLS. Gazda e de obicei mail.<domeniu> (vezi setările contului de e-mail la găzduire).
 */
return [
    'host' => 'mail.thinkopen.ro',
    'port' => 465,
    'user' => 'contact@thinkopen.ro',
    'pass' => 'PAROLA-CONTULUI-DE-EMAIL',
];
