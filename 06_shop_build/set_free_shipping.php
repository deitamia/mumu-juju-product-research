<?php
/**
 * Mumu & Juju: free shipping for orders of 39 EUR or more, Bulgaria and the rest of the EU only (Mia's OK, 4 Dec 2026).
 * The paid flat rate stays for smaller orders; the theme (v1.7.3) hides it when free shipping applies.
 *   wp eval-file set_free_shipping.php      Safe to run again. MJ_FREE_MIN=45 changes the amount.
 */
$min = getenv( 'MJ_FREE_MIN' ) ? getenv( 'MJ_FREE_MIN' ) : '39';
foreach ( WC_Shipping_Zones::get_zones() as $z ) {
	if ( ! in_array( $z['zone_name'], array( 'Bulgaria', 'European Union' ), true ) ) {
		continue;
	}
	$zone = new WC_Shipping_Zone( $z['id'] );
	$iid  = 0;
	foreach ( $zone->get_shipping_methods() as $m ) {
		if ( 'free_shipping' === $m->id ) {
			$iid = $m->get_instance_id();
		}
	}
	if ( ! $iid ) {
		$iid = $zone->add_shipping_method( 'free_shipping' );
	}
	update_option(
		'woocommerce_free_shipping_' . $iid . '_settings',
		array( 'title' => 'Free delivery', 'requires' => 'min_amount', 'min_amount' => $min, 'ignore_discounts' => 'no' )
	);
	WP_CLI::log( sprintf( '%-16s free delivery from %s EUR (method %d)', $z['zone_name'], $min, $iid ) );
}
WC_Cache_Helper::get_transient_version( 'shipping', true );
