<?php
/**
 * Mumu & Juju: test the delivery rules with a real cart (nothing is ordered, the cart is emptied again).
 *   wp eval-file test_shipping_rules.php
 * Each case: SKUs in the cart, destination country, what should be offered.
 */
$cases = array(
	array( array( 'R2-P26' ), 'BG', 'paid 2.99' ),               // 11.99
	array( array( 'R2-P09' ), 'BG', 'paid 2.99' ),               // 35.99, under 39
	array( array( 'R2-P09', 'R2-P26' ), 'BG', 'free' ),         // 47.98
	array( array( 'R2-P09', 'R2-P26' ), 'ES', 'free' ),
	array( array( 'R2-P26' ), 'ES', 'paid 3.99' ),
	array( array( 'R2-P09', 'R2-P26' ), 'US', 'paid 5.99' ),    // no free shipping outside the EU
	array( array( 'R2-P09', 'R2-P26' ), 'JP', 'paid 5.99' ),
	array( array( 'R2-P41' ), 'DE', 'none' ),                    // blocked for Germany
	array( array( 'R2-P41' ), 'BG', 'free' ),                      // 42.99, blocked only for Germany
	array( array( 'R2-P41', 'R2-P26' ), 'DE', 'none' ),         // one blocked item blocks the order
	array( array( 'R2-P27' ), 'PH', 'none' ),                    // blocked for the Philippines
	array( array( 'R2-P26' ), 'PH', 'paid 4.99' ),
	array( array( 'R2-P40' ), 'US', 'none' ),                    // blocked for the US
	array( array( 'R2-P02' ), 'FR', 'none' ),                    // blocked for France
	array( array( 'R2-P02' ), 'US', 'none' ),                    // plush toy, not sent to the US
	array( array( 'R2-P26' ), 'GB', 'none' ),                    // outside the delivery countries
	array( array( 'R2-P43' ), 'US', 'none' ),                    // supplier shipping too expensive
	array( array( 'R2-P43' ), 'PH', 'none' ),
	array( array( 'R2-P09' ), 'PH', 'none' ),
	array( array( 'R2-P30' ), 'PH', 'none' ),
	array( array( 'R2-P43' ), 'BG', 'free' ),                    // 58.99, still sold elsewhere
	array( array( 'R2-P30' ), 'US', 'paid 5.99' ),
);
wc_load_cart();
// Ordering may be switched off in the theme (mj_orders_open): the test still needs a cart.
add_filter( 'woocommerce_is_purchasable', '__return_true', 99 );
add_filter( 'woocommerce_variation_is_purchasable', '__return_true', 99 );
$fail = 0;
foreach ( $cases as $case ) {
	list( $skus, $cc, $want ) = $case;
	WC()->cart->empty_cart();
	foreach ( $skus as $sku ) {
		$found = get_posts( array( 'post_type' => 'product', 'post_status' => 'publish', 'meta_key' => '_sku', 'meta_value' => $sku, 'fields' => 'ids', 'numberposts' => 1 ) );
		$p     = wc_get_product( $found[0] );
		if ( $p->is_type( 'variable' ) ) {
			$vid = current( $p->get_children() );
			WC()->cart->add_to_cart( $p->get_id(), 1, $vid, wc_get_product( $vid )->get_variation_attributes() );
		} else {
			WC()->cart->add_to_cart( $p->get_id(), 1 );
		}
	}
	WC()->customer->set_shipping_country( $cc );
	WC()->customer->set_billing_country( $cc );
	WC()->customer->set_shipping_postcode( '' );
	WC()->customer->set_shipping_state( '' );
	WC()->cart->calculate_shipping();
	WC()->cart->calculate_totals();
	$got = array();
	foreach ( WC()->shipping()->get_packages() as $package ) {
		foreach ( $package['rates'] as $rate ) {
			$got[] = 'free_shipping' === $rate->method_id ? 'free' : 'paid ' . $rate->cost;
		}
	}
	$got = $got ? implode( ' + ', $got ) : 'none';
	$ok  = $got === $want;
	$fail += $ok ? 0 : 1;
	WP_CLI::log( sprintf( '%s  %-18s -> %s  subtotal %s  offered: %-10s expected: %s', $ok ? 'OK  ' : 'FAIL', implode( '+', $skus ), $cc, WC()->cart->get_subtotal(), $got, $want ) );
}
WC()->cart->empty_cart();
WP_CLI::log( $fail ? "FAILED: $fail" : 'All cases passed.' );
