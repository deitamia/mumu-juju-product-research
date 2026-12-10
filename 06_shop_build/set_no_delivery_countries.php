<?php
/**
 * Mumu & Juju: countries each product cannot be delivered to, as read on AliExpress on 3-4 Dec 2026
 * (14_delivery_times/delivery_by_country_2026-12-03.csv, plus R2-P02 for France from the sample).
 * Stored in the product meta _mj_no_delivery (comma-separated country codes); the theme (v1.7.3) reads it.
 *   wp eval-file set_no_delivery_countries.php     Safe to run again. To lift a block, empty the meta field.
 */
$blocks = array(
	// Supplier shipping far above our fee (Mia's OK, 5 Dec 2026): US $50.79 / PH 1,643 PHP; PH 1,773 PHP; PH 3,365 PHP
	'R2-P43' => 'PH,US',
	'R2-P09' => 'PH',
	'R2-P30' => 'PH',
	'R2-P46' => 'PH',
	'R2-P02' => 'FR',
	'R2-P37' => 'DE',
	'R2-P17' => 'DE',
	'R2-P27' => 'PH',
	'R2-P33' => 'PH',
	'R2-P41' => 'DE',
	'R2-P44' => 'PH',
	'R2-P06' => 'PH',
	'R2-P50' => 'PH',
	'R2-P01' => 'PH',
	'R2-P12' => 'PH',
	'R2-P11' => 'DE,PH',
	'R2-P24' => 'DE,PH',
	'R2-P15' => 'PH',
	'R2-P03' => 'PH',
	'R2-P18' => 'PH',
	'R2-P40' => 'US',
	'R3-P44' => 'DE',
	'R3-P27' => 'DE',
	'R3-P45' => 'DE',
	'R3-P07' => 'DE',
	'R3-P43' => 'PH',
	'R3-P49' => 'DE',
	'R3-P41' => 'DE',
	'R3-P47' => 'DE',
	'R3-P37' => 'DE,PH',
	'R3-P54' => 'DE',
	'R3-P50' => 'PH',
);
$n = 0;
foreach ( $blocks as $sku => $countries ) {
	$found = get_posts( array( 'post_type' => 'product', 'post_status' => 'any', 'meta_key' => '_sku', 'meta_value' => $sku, 'fields' => 'ids', 'numberposts' => 1 ) );
	if ( ! $found ) {
		WP_CLI::warning( "$sku not found" );
		continue;
	}
	update_post_meta( $found[0], '_mj_no_delivery', $countries );
	WP_CLI::log( sprintf( '%-8s #%d  no delivery to %s  (%s)', $sku, $found[0], $countries, get_the_title( $found[0] ) ) );
	$n++;
}
WC_Cache_Helper::get_transient_version( 'shipping', true );
WP_CLI::log( "Products with a country block: $n" );
