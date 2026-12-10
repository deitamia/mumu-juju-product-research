<?php
/** Mumu & Juju: read-only launch readiness check.   wp eval-file launch_check.php */
global $wpdb;
$l = function ( $k, $v ) { WP_CLI::log( str_pad( $k, 34 ) . ': ' . ( is_scalar( $v ) ? $v : wp_json_encode( $v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) ) ); };
$l( 'WP / WC / PHP', get_bloginfo( 'version' ) . ' / ' . WC()->version . ' / ' . PHP_VERSION );
$l( 'siteurl / home', get_option( 'siteurl' ) . ' ' . get_option( 'home' ) );
$l( 'theme', wp_get_theme()->get( 'Name' ) . ' ' . wp_get_theme()->get( 'Version' ) );
$l( 'blog_public (search engines)', get_option( 'blog_public' ) );
$l( 'mj_orders_open', get_option( 'mj_orders_open', 'no' ) );
$l( 'woocommerce_coming_soon', get_option( 'woocommerce_coming_soon' ) . ' store_pages_only=' . get_option( 'woocommerce_store_pages_only' ) );
$l( 'store notice', get_option( 'woocommerce_demo_store' ) . ' | ' . get_option( 'woocommerce_demo_store_notice' ) );
$l( 'WP_DEBUG / display', ( WP_DEBUG ? 'on' : 'off' ) . ' / ' . ini_get( 'display_errors' ) );
$l( 'currency / base', get_option( 'woocommerce_currency' ) . ' / ' . get_option( 'woocommerce_default_country' ) );
$l( 'store address', trim( get_option( 'woocommerce_store_address' ) . ', ' . get_option( 'woocommerce_store_postcode' ) . ' ' . get_option( 'woocommerce_store_city' ) ) );
$l( 'selling / shipping to', get_option( 'woocommerce_allowed_countries' ) . ' / ' . get_option( 'woocommerce_ship_to_countries' ) );
$l( 'taxes enabled', get_option( 'woocommerce_calc_taxes' ) . ' prices_include_tax=' . get_option( 'woocommerce_prices_include_tax' ) . ' rates=' . $wpdb->get_var( "SELECT COUNT(*) FROM {$wpdb->prefix}woocommerce_tax_rates" ) );
$l( 'guest checkout / accounts', get_option( 'woocommerce_enable_guest_checkout' ) . ' / signup_at_checkout=' . get_option( 'woocommerce_enable_signup_and_login_from_checkout' ) );
$gw = array();
foreach ( WC()->payment_gateways()->payment_gateways() as $g ) { $gw[ $g->id ] = $g->enabled; }
$l( 'payment gateways', $gw );
foreach ( array( 'shop', 'cart', 'checkout', 'myaccount', 'terms' ) as $p ) {
	$id = wc_get_page_id( $p );
	$l( "page: $p", $id > 0 ? "#$id " . get_post_status( $id ) . ' ' . get_permalink( $id ) : 'NOT SET' );
}
$l( 'privacy page', (int) get_option( 'wp_page_for_privacy_policy' ) . ' ' . get_post_status( (int) get_option( 'wp_page_for_privacy_policy' ) ) );
WP_CLI::log( '--- pages' );
foreach ( get_posts( array( 'post_type' => 'page', 'post_status' => array( 'publish', 'draft', 'private' ), 'numberposts' => -1, 'orderby' => 'ID', 'order' => 'ASC' ) ) as $p ) {
	preg_match_all( '/\[[A-Z][A-Z0-9 ,\/\-\.a-z]*\]|TODO|TBD|lorem|Sweet Pair|Nomi/i', wp_strip_all_tags( $p->post_content ), $m );
	$ph = array_unique( array_filter( $m[0], function ( $x ) { return ! preg_match( '/^\[(woocommerce|contact-form|cmplz|trp)/i', $x ); } ) );
	WP_CLI::log( sprintf( '#%d %-8s %-42s %5d chars %s', $p->ID, $p->post_status, $p->post_name, strlen( wp_strip_all_tags( $p->post_content ) ), $ph ? 'PLACEHOLDERS: ' . implode( ' ', $ph ) : '' ) );
}
WP_CLI::log( '--- posts' );
foreach ( get_posts( array( 'post_type' => 'post', 'post_status' => 'any', 'numberposts' => -1 ) ) as $p ) { WP_CLI::log( "#{$p->ID} {$p->post_status} {$p->post_title}" ); }
WP_CLI::log( '--- products' );
$c = wp_count_posts( 'product' );
$l( 'published / draft / private', "{$c->publish} / {$c->draft} / {$c->private}" );
$bad = array( 'no image' => array(), 'no price' => array(), 'out of stock' => array(), 'no sku' => array(), 'no category' => array(), 'no short text' => array(), 'no safety block' => array(), 'no supplier cost' => array(), 'forbidden word' => array(), 'price<=cost' => array(), 'variation no price' => array() );
foreach ( wc_get_products( array( 'status' => 'publish', 'limit' => -1 ) ) as $p ) {
	$s = $p->get_sku() ?: '#' . $p->get_id();
	if ( ! $p->get_image_id() ) { $bad['no image'][] = $s; }
	if ( '' === (string) $p->get_price() ) { $bad['no price'][] = $s; }
	if ( ! $p->is_in_stock() ) { $bad['out of stock'][] = $s; }
	if ( ! $p->get_sku() ) { $bad['no sku'][] = $s; }
	if ( ! $p->get_category_ids() ) { $bad['no category'][] = $s; }
	if ( strlen( wp_strip_all_tags( $p->get_short_description() ) ) < 20 ) { $bad['no short text'][] = $s; }
	$txt = $p->get_name() . ' ' . $p->get_short_description() . ' ' . $p->get_description();
	if ( false === stripos( $txt, 'Product safety information' ) ) { $bad['no safety block'][] = $s; }
	if ( preg_match( '/\b(official|original|licensed|bubu|dudu|disney|sanrio|hello kitty|pokemon|stitch)\b/i', $txt, $mm ) ) { $bad['forbidden word'][] = "$s({$mm[0]})"; }
	if ( $p->is_type( 'variable' ) ) {
		foreach ( $p->get_children() as $vid ) { $v = wc_get_product( $vid ); if ( $v && '' === (string) $v->get_price() ) { $bad['variation no price'][] = $s; break; } }
	}
}
foreach ( $bad as $k => $v ) { $l( $k, count( $v ) . ( $v ? ' ' . implode( ',', array_slice( $v, 0, 15 ) ) : '' ) ); }
WP_CLI::log( '--- shipping' );
foreach ( WC_Shipping_Zones::get_zones() as $z ) { $m = array(); foreach ( $z['shipping_methods'] as $sm ) { $m[] = $sm->id . ':' . $sm->enabled . ':' . ( $sm->get_option( 'cost' ) ?: $sm->get_option( 'min_amount' ) ); } $l( $z['zone_name'], implode( ' ', $m ) ); }
WP_CLI::log( '--- email' );
$l( 'admin_email', preg_replace( '/^(.).*(@.*)$/', '$1***$2', get_option( 'admin_email' ) ) );
$l( 'woo from', get_option( 'woocommerce_email_from_name' ) . ' <' . preg_replace( '/^(.).*(@.*)$/', '$1***$2', get_option( 'woocommerce_email_from_address' ) ) . '>' );
WP_CLI::log( '--- plugins' );
$up = get_site_transient( 'update_plugins' );
foreach ( get_option( 'active_plugins' ) as $pl ) { $d = get_plugin_data( WP_PLUGIN_DIR . '/' . $pl, false, false ); WP_CLI::log( '  ' . $d['Name'] . ' ' . $d['Version'] . ( isset( $up->response[ $pl ] ) ? '  UPDATE -> ' . $up->response[ $pl ]->new_version : '' ) ); }
$l( 'users (admins)', count( get_users( array( 'role' => 'administrator' ) ) ) );
$l( 'orders so far', $wpdb->get_var( "SELECT COUNT(*) FROM {$wpdb->prefix}wc_orders WHERE type='shop_order'" ) );
$l( 'untranslated bg rows', $wpdb->get_var( "SELECT COUNT(*) FROM {$wpdb->prefix}trp_dictionary_en_us_bg_bg WHERE status=0" ) );
$l( 'menus/nav hello-world comments', wp_count_comments()->total_comments );
$l( 'permalink', get_option( 'permalink_structure' ) );
$l( 'cron disabled', defined( 'DISABLE_WP_CRON' ) && DISABLE_WP_CRON ? 'yes' : 'no' );
