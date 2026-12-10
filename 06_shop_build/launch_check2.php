<?php
/** Mumu & Juju: launch check part 2 (payments, DSers link, mail). Read-only. */
global $wpdb;
foreach ( WC()->payment_gateways()->payment_gateways() as $g ) {
	if ( 'yes' === $g->enabled ) { WP_CLI::log( 'gateway ' . $g->id . ' enabled, available at checkout: ' . ( $g->is_available() ? 'YES' : 'no' ) . ( method_exists( $g, 'is_connected' ) ? ' connected: ' . ( $g->is_connected() ? 'yes' : 'no' ) : '' ) ); }
}
WP_CLI::log( 'available gateways: ' . implode( ',', array_keys( WC()->payment_gateways()->get_available_payment_gateways() ) ) );
foreach ( $wpdb->get_results( "SELECT description, permissions, last_access FROM {$wpdb->prefix}woocommerce_api_keys" ) as $k ) { WP_CLI::log( "API key: {$k->description} | {$k->permissions} | last used {$k->last_access}" ); }
foreach ( $wpdb->get_results( "SELECT name, status, delivery_url FROM {$wpdb->prefix}wc_webhooks" ) as $w ) { WP_CLI::log( 'webhook: ' . $w->name . ' ' . $w->status . ' ' . wp_parse_url( $w->delivery_url, PHP_URL_HOST ) ); }
WP_CLI::log( 'product meta keys with dsers/ali: ' . implode( ',', $wpdb->get_col( "SELECT DISTINCT meta_key FROM {$wpdb->postmeta} WHERE meta_key LIKE '%dsers%' OR meta_key LIKE '%ali%' OR meta_key LIKE '%supplier%' OR meta_key LIKE '%cost%' LIMIT 20" ) ) );
WP_CLI::log( 'SMTP plugin: ' . ( has_action( 'phpmailer_init' ) ? 'hooked' : 'none (PHP mail)' ) );
WP_CLI::log( 'CF7 forms: ' . wp_count_posts( 'wpcf7_contact_form' )->publish . ', stored messages: ' . array_sum( (array) wp_count_posts( 'flamingo_inbound' ) ) );
foreach ( get_posts( array( 'post_type' => 'wpcf7_contact_form', 'numberposts' => -1 ) ) as $f ) { $m = get_post_meta( $f->ID, '_mail', true ); WP_CLI::log( '  form "' . $f->post_title . '" to: ' . preg_replace( '/([\w\[])[^@\s]*(@|\])/', '$1***$2', $m['recipient'] ?? '' ) . ' from: ' . preg_replace( '/<(.)[^@]*@/', '<$1***@', $m['sender'] ?? '' ) ); }
WP_CLI::log( 'Complianz wizard regions/banner: ' . wp_json_encode( array_intersect_key( (array) get_option( 'cmplz_options' ), array_flip( array( 'regions', 'uses_cookies', 'compile_statistics', 'country_company' ) ) ) ) );
WP_CLI::log( 'emails enabled: ' . implode( ',', array_keys( array_filter( WC()->mailer()->get_emails(), function ( $e ) { return $e->is_enabled(); } ) ) ) );
