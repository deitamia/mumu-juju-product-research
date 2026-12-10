<?php
/**
 * Mumu & Juju: shipping fees by country (Mia's choice, 3 Dec 2026: all four zones, low fees, no free-shipping rule yet).
 *   wp eval-file set_shipping_rates.php     Safe to run again: a zone that already has a flat rate gets its cost updated.
 * Bulgaria 2.99 | rest of EU 3.99 | United States 5.99 | Philippines 4.99 | rest of Asia 5.99 | everywhere else: no delivery.
 * Toys are not delivered to the United States: see the woocommerce_package_rates filter in the theme's functions.php.
 */
$fees = array( 'Bulgaria' => '2.99', 'European Union' => '3.99', 'United States' => '5.99', 'Philippines' => '4.99', 'Rest of Asia' => '5.99' );

$zones = array();
foreach ( WC_Shipping_Zones::get_zones() as $z ) {
	$zones[ $z['zone_name'] ] = (int) $z['id'];
}
if ( ! isset( $zones['Bulgaria'] ) ) {          // Bulgaria gets its own zone, checked before the EU zone
	$bg = new WC_Shipping_Zone();
	$bg->set_zone_name( 'Bulgaria' );
	$bg->set_zone_order( 0 );
	$bg->add_location( 'BG', 'country' );
	$zones['Bulgaria'] = $bg->save();
	WP_CLI::log( 'Zone "Bulgaria" created.' );
}
$order = 1;
foreach ( $fees as $name => $cost ) {
	if ( ! isset( $zones[ $name ] ) ) {
		WP_CLI::warning( "Zone \"$name\" not found" );
		continue;
	}
	$zone = new WC_Shipping_Zone( $zones[ $name ] );
	$zone->set_zone_order( 'Bulgaria' === $name ? 0 : $order++ );
	$zone->save();
	$iid = 0;
	foreach ( $zone->get_shipping_methods() as $m ) {
		if ( 'flat_rate' === $m->id ) {
			$iid = $m->get_instance_id();
		}
	}
	if ( ! $iid ) {
		$iid = $zone->add_shipping_method( 'flat_rate' );
	}
	update_option( 'woocommerce_flat_rate_' . $iid . '_settings', array( 'title' => 'Standard delivery', 'tax_status' => 'none', 'cost' => $cost ) );
	WP_CLI::log( sprintf( '%-16s %s EUR (method %d)', $name, $cost, $iid ) );
}
WC_Cache_Helper::get_transient_version( 'shipping', true );
