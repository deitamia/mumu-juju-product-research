<?php
/** Mumu & Juju: WooPayments status (read-only). */
if ( ! class_exists( 'WC_Payments' ) ) { WP_CLI::log( 'WooPayments not loaded' ); return; }
try {
	$mode = WC_Payments::mode();
	WP_CLI::log( 'mode: test=' . ( $mode->is_test() ? 'yes' : 'no' ) . ' dev/sandbox=' . ( $mode->is_dev() ? 'yes' : 'no' ) . ( method_exists( $mode, 'is_test_mode_onboarding' ) ? ' test-onboarding=' . ( $mode->is_test_mode_onboarding() ? 'yes' : 'no' ) : '' ) );
	$acc = WC_Payments::get_account_service();
	$st  = $acc->get_account_status_data();
	WP_CLI::log( 'account: ' . wp_json_encode( array_intersect_key( (array) $st, array_flip( array( 'status', 'country', 'paymentsEnabled', 'detailsSubmitted', 'deposits', 'currentDeadline', 'pastDue', 'testDrive', 'isLive' ) ) ) ) );
	WP_CLI::log( 'live account: ' . ( method_exists( $acc, 'get_is_live' ) ? ( $acc->get_is_live() ? 'yes' : 'no' ) : '?' ) );
} catch ( Throwable $e ) { WP_CLI::log( 'error: ' . $e->getMessage() ); }
$o = get_option( 'woocommerce_woocommerce_payments_settings', array() );
WP_CLI::log( 'settings: ' . wp_json_encode( array_intersect_key( (array) $o, array_flip( array( 'enabled', 'test_mode', 'manual_capture', 'upe_enabled_payment_method_ids' ) ) ) ) );
WP_CLI::log( 'plugin activated: ' . gmdate( 'Y-m-d H:i', filemtime( WP_PLUGIN_DIR . '/woocommerce-payments' ) ) );
