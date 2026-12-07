<?php
/*
 * Theatrum Tech: primește propunerile din formularul de pe /suggest.html (o companie nouă sau o corectură).
 *
 * GET  /submit.php?token  → un jeton semnat cu ora la care s-a deschis formularul (îl cere scriptul paginii).
 * POST /submit.php        → verifică jetonul (cel puțin 4 secunde și cel mult 12 ore), câmpul-capcană și limita de
 *                           5 propuneri pe oră de la aceeași adresă, apoi scrie propunerea, câte una pe rând (JSON),
 *                           în sugestii/sugestii.jsonl și trimite un e-mail de înștiințare.
 *
 * Fără cookie-uri. Adresa IP nu se păstrează: doar o amprentă (hash cu cheia serverului) pentru limită, cel mult o oră.
 * Dosarul sugestii/ e închis vizitatorilor (.htaccess); cheia se face singură la prima folosire.
 */
declare(strict_types=1);

const NOTIFICA = 'contact@thinkopen.ro';
const DOSAR = __DIR__ . '/sugestii';
const PE_ORA = 5;

header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function cheie(): string
{
    if (!is_dir(DOSAR)) {
        mkdir(DOSAR, 0750, true);
    }
    if (!file_exists(DOSAR . '/.htaccess')) {
        file_put_contents(DOSAR . '/.htaccess', "Require all denied\n");
    }
    $f = DOSAR . '/cheie.php';
    if (!file_exists($f)) {
        file_put_contents($f, "<?php return '" . bin2hex(random_bytes(32)) . "';\n", LOCK_EX);
    }
    return (string) require $f;
}

function semneaza(int $t): string
{
    return $t . '.' . hash_hmac('sha256', 'theatrum|' . $t, cheie());
}

function inapoi(string $stare): never
{
    header('Location: /suggest.html?' . $stare . '#form', true, 303);
    exit;
}

function camp(string $k, int $max): string
{
    $v = trim((string) ($_POST[$k] ?? ''));
    $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '';
    return mb_substr($v, 0, $max);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['token'])) {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['token' => semneaza(time())]);
    exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: /suggest.html', true, 303);
    exit;
}

// roboții: câmpul-capcană (ascuns oamenilor) și jetonul
if (camp('website', 200) !== '') {
    inapoi('sent=1');           // robotul crede că a reușit; nu se scrie nimic
}
[$t, $semn] = array_pad(explode('.', camp('token', 200), 2), 2, '');
$t = (int) $t;
if ($t === 0 || !hash_equals(semneaza($t), $t . '.' . $semn) || time() - $t < 4 || time() - $t > 43200) {
    inapoi('error=token');
}

// cel mult PE_ORA propuneri pe oră de la aceeași adresă (doar amprenta, ștearsă după o oră)
$amprenta = hash_hmac('sha256', (string) ($_SERVER['REMOTE_ADDR'] ?? ''), cheie());
$fl = DOSAR . '/limite.json';
$h = fopen($fl, 'c+');
flock($h, LOCK_EX);
$lim = json_decode(stream_get_contents($h) ?: '{}', true) ?: [];
$acum = time();
foreach ($lim as $k => $ore) {
    $lim[$k] = array_values(array_filter($ore, fn($x) => $acum - $x < 3600));
    if (!$lim[$k]) {
        unset($lim[$k]);
    }
}
if (count($lim[$amprenta] ?? []) >= PE_ORA) {
    flock($h, LOCK_UN);
    fclose($h);
    inapoi('error=limit');
}
$lim[$amprenta][] = $acum;
ftruncate($h, 0);
rewind($h);
fwrite($h, json_encode($lim));
flock($h, LOCK_UN);
fclose($h);

// propunerea
$fel = camp('kind', 10) === 'fix' ? 'fix' : 'new';
$p = [
    'date' => gmdate('Y-m-d\TH:i:s\Z'),
    'kind' => $fel,
    'company' => camp('fix_slug', 80),
    'name' => camp('name', 100),
    'url' => camp('url', 300),
    'country' => strtoupper(camp('country', 2)),
    'city' => camp('city', 80),
    'founded' => camp('founded', 4),
    'category' => camp('category', 30),
    'description' => camp('description', 600),
    'open_source' => camp('open_source', 10),
    'self_hostable' => camp('self_hostable', 10),
    'replaces' => camp('replaces', 300),
    'note' => camp('note', 2000),
    'source' => camp('source', 300),
    'contact' => camp('contact', 120),
];
if ($p['name'] === '' || ($fel === 'new' && !preg_match('#^https?://[^\s/]+\.[^\s]+#i', $p['url']))) {
    inapoi('error=fields');
}
if ($fel === 'fix' && $p['note'] === '') {
    inapoi('error=fields');
}
if ($p['contact'] !== '' && !filter_var($p['contact'], FILTER_VALIDATE_EMAIL)) {
    $p['contact'] = '';
}
file_put_contents(DOSAR . '/sugestii.jsonl', json_encode($p, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);

// înștiințarea (dacă serverul poate trimite e-mail; propunerea e oricum salvată)
$text = "O propunere nouă pe Theatrum Tech (" . ($fel === 'fix' ? 'corectură' : 'companie nouă') . "):\n\n";
foreach ($p as $k => $v) {
    if ($v !== '') {
        $text .= str_pad($k, 14) . $v . "\n";
    }
}
$text .= "\nToate propunerile: sugestii/sugestii.jsonl pe server.\n";
// Înștiințarea: prin SMTP dacă există sugestii/smtp.php (vezi smtp.exemplu.php), altfel prin mail().
// Orice eroare se notează în sugestii/erori.log; propunerea rămâne oricum salvată, vizitatorul vede „Thank you”.
$subiect = '=?UTF-8?B?' . base64_encode('Theatrum Tech: ' . ($fel === 'fix' ? 'corectură pentru ' : 'propunere: ') . $p['name']) . '?=';
try {
    if (is_file(DOSAR . '/smtp.php')) {
        smtp_trimite(require DOSAR . '/smtp.php', NOTIFICA, $subiect, $text);
    } else {
        if (!function_exists('mail')) {
            throw new RuntimeException('funcția mail() nu există pe acest server');
        }
        if (!@mail(NOTIFICA, $subiect, $text, "From: Theatrum Tech <" . NOTIFICA . ">\r\nContent-Type: text/plain; charset=utf-8")) {
            throw new RuntimeException('mail() a întors false: ' . (error_get_last()['message'] ?? 'fără mesaj'));
        }
    }
} catch (Throwable $err) {
    file_put_contents(DOSAR . '/erori.log', gmdate('c') . ' ' . $err->getMessage() . "\n", FILE_APPEND | LOCK_EX);
}

inapoi('sent=1');

/**
 * Trimite un e-mail text prin SMTP autentificat (SSL pe 465 sau STARTTLS pe 587), fără biblioteci.
 * $c: ['host' => 'mail.thinkopen.ro', 'port' => 465, 'user' => 'contact@thinkopen.ro', 'pass' => '…']
 */
function smtp_trimite(array $c, string $catre, string $subiect, string $text): void
{
    $port = (int) ($c['port'] ?? 465);
    $ctx = stream_context_create(['ssl' => ['peer_name' => $c['host'], 'verify_peer' => $c['verifica'] ?? true, 'verify_peer_name' => $c['verifica'] ?? true]]);
    $ssl = (bool) ($c['ssl'] ?? ($port === 465));   // SSL de la început (465) sau STARTTLS (587)
    $s = @stream_socket_client(($ssl ? 'ssl://' : 'tcp://') . $c['host'] . ':' . $port, $nr, $msg, 15, STREAM_CLIENT_CONNECT, $ctx);
    if (!$s) {
        throw new RuntimeException("SMTP: nu mă pot conecta la {$c['host']}:$port ($msg)");
    }
    stream_set_timeout($s, 15);
    // $pas = eticheta din erori.log (niciodată textul trimis: la autentificare ar fi utilizatorul și parola)
    $cere = function (?string $linie, int $cod, string $pas) use ($s): string {
        if ($linie !== null) {
            fwrite($s, $linie . "\r\n");
        }
        $r = '';
        while (($l = fgets($s, 1024)) !== false) {
            $r .= $l;
            if (isset($l[3]) && $l[3] === ' ') {
                break;
            }
        }
        if ((int) substr($r, 0, 3) !== $cod) {
            throw new RuntimeException("SMTP: $pas → " . trim($r));
        }
        return $r;
    };
    $gazda = $_SERVER['SERVER_NAME'] ?? 'localhost';
    $cere(null, 220, 'salut');
    $cere("EHLO $gazda", 250, 'EHLO');
    if (!$ssl) {
        $cere('STARTTLS', 220, 'STARTTLS');
        if (!stream_socket_enable_crypto($s, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)) {
            throw new RuntimeException('SMTP: STARTTLS a eșuat');
        }
        $cere("EHLO $gazda", 250, 'EHLO');
    }
    $cere('AUTH LOGIN', 334, 'AUTH');
    $cere(base64_encode($c['user']), 334, 'utilizator');
    $cere(base64_encode($c['pass']), 235, 'parola (respinsă)');
    $cere("MAIL FROM:<{$c['user']}>", 250, 'MAIL FROM');
    $cere("RCPT TO:<$catre>", 250, 'RCPT TO');
    $cere('DATA', 354, 'DATA');
    $corp = preg_replace('/^\./m', '..', str_replace(["\r\n", "\r"], "\n", $text));
    $mesaj = "From: Theatrum Tech <{$c['user']}>\r\nTo: <$catre>\r\nSubject: $subiect\r\nDate: " . date('r') .
        "\r\nMessage-ID: <" . bin2hex(random_bytes(12)) . "@" . substr(strrchr($c['user'], '@'), 1) . ">\r\nMIME-Version: 1.0\r\n" .
        "Content-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" .
        chunk_split(base64_encode($corp)) . "\r\n.";
    $cere($mesaj, 250, 'mesajul');
    @fwrite($s, "QUIT\r\n");
    fclose($s);
}
