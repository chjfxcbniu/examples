#!/usr/bin/perl

use v5.42;
use warnings;
use strict;

use HTTP::Daemon;
use HTTP::Response;

my $d = HTTP::Daemon->new(
    LocalPort => 8080,
    ReuseAddr => 1
) || die;

while (my $client_connection = $d->accept) {
    my $request = $client_connection->get_request;
    my $response = HTTP::Response->new(200);
    $response->content("Hello, World!\n");
    $client_connection->send_response($response);
}
