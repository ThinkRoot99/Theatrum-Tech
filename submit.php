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
// Pe unele găzduiri mail() e oprită (atunci PHP 8 aruncă o eroare, nu un avertisment): propunerea rămâne salvată,
// vizitatorul vede „Thank you”, iar motivul se notează în sugestii/erori.log.
$subiect = '=?UTF-8?B?' . base64_encode('Theatrum Tech: ' . ($fel === 'fix' ? 'corectură pentru ' : 'propunere: ') . $p['name']) . '?=';
$antet = "From: Theatrum Tech <" . NOTIFICA . ">\r\nContent-Type: text/plain; charset=utf-8";
try {
    if (!function_exists('mail')) {
        throw new RuntimeException('funcția mail() nu există pe acest server');
    }
    if (!@mail(NOTIFICA, $subiect, $text, $antet)) {
        throw new RuntimeException('mail() a întors false: ' . (error_get_last()['message'] ?? 'fără mesaj'));
    }
} catch (Throwable $err) {
    file_put_contents(DOSAR . '/erori.log', gmdate('c') . ' ' . $err->getMessage() . "\n", FILE_APPEND | LOCK_EX);
}

inapoi('sent=1');
