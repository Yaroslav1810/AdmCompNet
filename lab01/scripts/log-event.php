<?php
define('OC_CONSOLE', 1);
require_once '/var/www/html/lib/base.php';
$logger = \OC::$server->get(\Psr\Log\LoggerInterface::class);
$logger->warning('lab01: logging pipeline check', ['app' => 'lab01']);
echo "Test event written through Nextcloud logger\n";
