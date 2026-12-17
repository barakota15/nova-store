<?php
/**
 * Nova Store – one-shot site configuration script (runs inside the local WordPress Playground).
 * Copied to the WordPress root and executed once via http://127.0.0.1:5111/nova-setup.php?key=nova2026
 */
if ( ! defined( 'WP_ADMIN' ) ) { define( 'WP_ADMIN', true ); }
$wp_load = file_exists( '/wordpress/wp-load.php' ) ? '/wordpress/wp-load.php' : __DIR__ . '/wp-load.php';
require_once $wp_load;
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
require_once ABSPATH . 'wp-admin/includes/image.php';
require_once ABSPATH . 'wp-admin/includes/post.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';
wp_set_current_user( 1 );
$nova_raw_base = 'https://raw.githubusercontent.com/barakota15/nova-store/main/';
$nova_assets_dir = is_dir( '/wordpress/nova-assets' ) ? '/wordpress/nova-assets' : '/assets';
$log = function ( $m ) {};

/* ---------------- Settings > General / Reading / Permalinks ---------------- */
update_option( 'blogname', 'Nova Store' );
update_option( 'blogdescription', 'Smart Technology for Less – تكنولوجيا ذكية بسعر أقل' );
update_option( 'WPLANG', 'ar' );
update_option( 'admin_email', 'support@novastore.eg' );
update_option( 'timezone_string', 'Africa/Cairo' );
update_option( 'date_format', 'j F Y' );
update_option( 'permalink_structure', '/%postname%/' );
update_user_meta( 1, 'locale', '' );
update_user_meta( 1, 'show_admin_bar_front', 'false' );

/* Silence first-run redirects / wizards so wp-admin screenshots are clean */
delete_transient( 'elementor_activation_redirect' );
delete_transient( '_elementor_activation_redirect' );
update_option( 'elementor_onboarded', true );
update_option( 'elementor_tracker_notice', '1' );
update_option( 'elementor_allow_tracking', 'no' );
delete_transient( 'wpforms_activation_redirect' );
update_option( 'wpforms_activation_redirect_done', true );
$wpseo = get_option( 'wpseo', [] );
if ( is_array( $wpseo ) ) {
	$wpseo['show_onboarding_notice']         = false;
	$wpseo['dismiss_configuration_workout_notice'] = true;
	$wpseo['should_redirect_after_install_free']   = false;
	$wpseo['first_time_install']             = false;
	update_option( 'wpseo', $wpseo );
}
delete_option( 'wpseo_activation_redirect' );

/* ---------------- Media library ---------------- */
function nova_media( $file, $title, $alt ) {
	global $nova_assets_dir, $nova_raw_base;
	$existing = get_posts( [ 'post_type' => 'attachment', 'title' => $title, 'posts_per_page' => 1, 'post_status' => 'any' ] );
	if ( $existing ) { return $existing[0]->ID; }
	$local = rtrim( $nova_assets_dir, '/' ) . '/' . $file;
	if ( file_exists( $local ) ) {
		$tmp = wp_tempnam( $file );
		copy( $local, $tmp );
	} else {
		$tmp = download_url( $nova_raw_base . 'assets/' . $file );
		if ( is_wp_error( $tmp ) ) { return 0; }
	}
	$id = media_handle_sideload( [ 'name' => $file, 'tmp_name' => $tmp ], 0, $title );
	if ( is_wp_error( $id ) ) { @unlink( $tmp ); return 0; }
	update_post_meta( $id, '_wp_attachment_image_alt', $alt );
	return $id;
}
$img = [
	'logo'    => nova_media( 'logo.png', 'Nova Store Logo', 'شعار Nova Store' ),
	'favicon' => nova_media( 'favicon.png', 'Nova Store Favicon', 'أيقونة Nova Store' ),
	'hero'    => nova_media( 'hero.jpg', 'Nova Store Hero – Tech Gadgets', 'سماعات وساعة ذكية وشاحن وباور بانك على خلفية كحلية' ),
	'catalog' => nova_media( 'catalog.jpg', 'Nova Store Catalog Flat-lay', 'كتالوج منتجات Nova Store' ),
	'blog'    => nova_media( 'blog.jpg', 'Nova Store Blog – Smart Accessories Guide', 'شابة تعمل على اللابتوب مع سماعات وساعة ذكية وباور بانك' ),
];
$src = function ( $k, $size = 'large' ) use ( $img ) { $s = wp_get_attachment_image_src( $img[ $k ], $size ); return $s ? $s[0] : ''; };
$log( 'media: ' . json_encode( $img ) );
set_theme_mod( 'custom_logo', $img['logo'] );
update_option( 'site_icon', $img['favicon'] );

/* ---------------- Block helpers ---------------- */
function b_p( $t, $c = '' ) { $a = $c ? ' {"className":"' . $c . '"}' : ''; $cl = $c ? ' class="' . $c . '"' : ''; return "<!-- wp:paragraph$a -->\n<p$cl>$t</p>\n<!-- /wp:paragraph -->\n"; }
function b_h( $t, $l = 2, $c = '' ) {
	$attrs = []; if ( 2 !== $l ) { $attrs['level'] = $l; } if ( $c ) { $attrs['className'] = $c; }
	$a = $attrs ? ' ' . wp_json_encode( $attrs, JSON_UNESCAPED_UNICODE ) : '';
	return "<!-- wp:heading$a -->\n<h$l class=\"wp-block-heading" . ( $c ? " $c" : '' ) . "\">$t</h$l>\n<!-- /wp:heading -->\n";
}
function b_g( $inner, $c ) { return "<!-- wp:group {\"className\":\"$c\",\"layout\":{\"type\":\"default\"}} -->\n<div class=\"wp-block-group $c\">$inner</div>\n<!-- /wp:group -->\n"; }
function b_cols( $cols, $c = '' ) {
	$a = $c ? ' {"className":"' . $c . '"}' : '';
	$o = "<!-- wp:columns$a -->\n<div class=\"wp-block-columns" . ( $c ? " $c" : '' ) . "\">";
	foreach ( $cols as $col ) {
		if ( is_array( $col ) ) {
			$o .= "<!-- wp:column {\"width\":\"{$col[1]}\"} -->\n<div class=\"wp-block-column\" style=\"flex-basis:{$col[1]}\">{$col[0]}</div>\n<!-- /wp:column -->\n";
		} else {
			$o .= "<!-- wp:column -->\n<div class=\"wp-block-column\">$col</div>\n<!-- /wp:column -->\n";
		}
	}
	return $o . "</div>\n<!-- /wp:columns -->\n";
}
function b_img( $id, $url, $alt, $c = '' ) {
	$cls = $c ? " $c" : '';
	$ca  = $c ? ',"className":"' . $c . '"' : '';
	return "<!-- wp:image {\"id\":$id,\"sizeSlug\":\"large\",\"linkDestination\":\"none\"$ca} -->\n<figure class=\"wp-block-image size-large$cls\"><img src=\"$url\" alt=\"$alt\" class=\"wp-image-$id\"/></figure>\n<!-- /wp:image -->\n";
}
function b_btns( $btns ) {
	$o = "<!-- wp:buttons -->\n<div class=\"wp-block-buttons\">";
	foreach ( $btns as $b ) {
		$o .= "<!-- wp:button {\"className\":\"{$b[2]}\"} -->\n<div class=\"wp-block-button {$b[2]}\"><a class=\"wp-block-button__link wp-element-button\" href=\"{$b[1]}\">{$b[0]}</a></div>\n<!-- /wp:button -->\n";
	}
	return $o . "</div>\n<!-- /wp:buttons -->\n";
}
function b_list( $items, $c = '' ) {
	$a = $c ? ' {"className":"' . $c . '"}' : '';
	$o = "<!-- wp:list$a -->\n<ul class=\"wp-block-list" . ( $c ? " $c" : '' ) . "\">";
	foreach ( $items as $i ) { $o .= "<!-- wp:list-item -->\n<li>$i</li>\n<!-- /wp:list-item -->\n"; }
	return $o . "</ul>\n<!-- /wp:list -->\n";
}
function b_table( $head, $rows, $c = '' ) {
	$a = $c ? ' {"className":"' . $c . '"}' : '';
	$o = "<!-- wp:table$a -->\n<figure class=\"wp-block-table" . ( $c ? " $c" : '' ) . "\"><table class=\"has-fixed-layout\"><thead><tr>";
	foreach ( $head as $h ) { $o .= "<th>$h</th>"; }
	$o .= '</tr></thead><tbody>';
	foreach ( $rows as $r ) { $o .= '<tr>'; foreach ( $r as $d ) { $o .= "<td>$d</td>"; } $o .= '</tr>'; }
	return $o . "</tbody></table></figure>\n<!-- /wp:table -->\n";
}
function b_sc( $s ) { return "<!-- wp:shortcode -->\n$s\n<!-- /wp:shortcode -->\n"; }
function b_sep() { return "<!-- wp:separator {\"className\":\"nv-sep\"} -->\n<hr class=\"wp-block-separator has-alpha-channel-opacity nv-sep\"/>\n<!-- /wp:separator -->\n"; }
function b_wrap( $inner ) { return b_g( $inner, 'nv-wrap' ); }
function b_banner( $eyebrow, $title, $sub, $cls = 'nv-banner' ) {
	return b_g( b_wrap( b_p( $eyebrow, 'nv-eyebrow' ) . b_h( $title, 1, 'nv-banner-title' ) . b_p( $sub, 'nv-banner-sub' ) ), $cls );
}

/* ---------------- Products data (from the Nova Store plan) ---------------- */
$products = [
	[ '🎧', 'سماعات لاسلكية', '450 – 1,200 ج.م', 'سماعات Bluetooth بعزل ضوضاء وبطارية تدوم طوال اليوم، مثالية للمحاضرات والعمل والمواصلات.', 'ضمان 6 أشهر ضد عيوب الصناعة' ],
	[ '⌚', 'ساعات ذكية', '650 – 1,800 ج.م', 'تتبّع الخطوات والنوم ونبض القلب وإشعارات الهاتف بشاشة واضحة وبطارية تصل إلى 7 أيام.', 'ضمان 6 أشهر + استبدال خلال 14 يومًا' ],
	[ '⚡', 'شواحن سريعة', '250 – 600 ج.م', 'شواحن GaN بقدرة 20W – 65W بمنافذ USB-C متعددة تشحن الهاتف واللابتوب بأمان وسرعة.', 'حماية ذكية من الحرارة والجهد الزائد' ],
	[ '🔋', 'باور بانك', '550 – 1,400 ج.م', 'بطاريات محمولة 10,000 – 20,000 mAh بشحن سريع ومؤشر رقمي، رفيق يومك خارج المنزل.', 'خلايا ليثيوم معتمدة + ضمان 6 أشهر' ],
	[ '🧩', 'ملحقات تقنية متنوعة', '150 – 450 ج.م', 'كابلات شحن مقوّاة، حوامل هواتف ولابتوب، جرابات وحوافظ عملية لكل يوم.', 'جودة مختبرة وأسعار في المتناول' ],
];

/* ---------------- WPForms Lite – order / inquiry form ---------------- */
$form_title = 'نموذج الطلب والاستفسار – Nova Store';
$form = get_posts( [ 'post_type' => 'wpforms', 'title' => $form_title, 'posts_per_page' => 1, 'post_status' => 'any' ] );
$form_id = $form ? $form[0]->ID : wp_insert_post( [ 'post_type' => 'wpforms', 'post_status' => 'publish', 'post_title' => $form_title, 'post_content' => '{}' ] );
$gov = [ 'القاهرة', 'الجيزة', 'الإسكندرية', 'القليوبية', 'الدقهلية', 'الشرقية', 'الغربية', 'المنوفية', 'البحيرة', 'دمياط', 'بورسعيد', 'الإسماعيلية', 'السويس', 'الفيوم', 'بني سويف', 'المنيا', 'أسيوط', 'سوهاج', 'قنا', 'الأقصر', 'أسوان', 'البحر الأحمر', 'مطروح', 'شمال سيناء', 'جنوب سيناء', 'كفر الشيخ', 'الوادي الجديد' ];
$gov_choices = []; foreach ( $gov as $i => $g ) { $gov_choices[ $i + 1 ] = [ 'label' => $g, 'value' => '', 'image' => '' ]; }
$prod_choices = []; foreach ( [ 'سماعات لاسلكية', 'ساعة ذكية', 'شاحن سريع', 'باور بانك', 'ملحقات تقنية' ] as $i => $g ) { $prod_choices[ $i + 1 ] = [ 'label' => $g, 'value' => '', 'image' => '' ]; }
$form_data = [
	'id'       => (string) $form_id,
	'field_id' => 6,
	'fields'   => [
		'1' => [ 'id' => '1', 'type' => 'name', 'label' => 'الاسم الكامل', 'format' => 'simple', 'required' => '1', 'size' => 'large', 'simple_placeholder' => 'اكتب اسمك بالكامل' ],
		'2' => [ 'id' => '2', 'type' => 'text', 'label' => 'رقم الهاتف', 'required' => '1', 'size' => 'large', 'placeholder' => '01xxxxxxxxx' ],
		'3' => [ 'id' => '3', 'type' => 'select', 'label' => 'المحافظة', 'choices' => $gov_choices, 'required' => '1', 'size' => 'large', 'placeholder' => 'اختر المحافظة' ],
		'4' => [ 'id' => '4', 'type' => 'radio', 'label' => 'المنتج المطلوب', 'choices' => $prod_choices, 'required' => '1', 'input_columns' => 'inline' ],
		'5' => [ 'id' => '5', 'type' => 'textarea', 'label' => 'ملاحظاتك', 'size' => 'medium', 'placeholder' => 'اكتب الموديل أو اللون أو أي تفاصيل تساعدنا في خدمتك' ],
	],
	'settings' => [
		'form_title'             => $form_title,
		'form_desc'              => '',
		'submit_text'            => 'تأكيد الاستفسار',
		'submit_text_processing' => 'جارٍ الإرسال...',
		'antispam_v3'            => '1',
		'ajax_submit'            => '1',
		'notification_enable'    => '1',
		'notifications'          => [ '1' => [ 'email' => '{admin_email}', 'subject' => 'استفسار جديد من متجر Nova Store', 'sender_name' => 'Nova Store', 'sender_address' => '{admin_email}', 'message' => '{all_fields}' ] ],
		'confirmations'          => [ '1' => [ 'type' => 'message', 'message' => '<p>شكرًا لتواصلك مع Nova Store! سيتصل بك فريق المبيعات خلال 24 ساعة لتأكيد طلبك.</p>', 'message_scroll' => '1' ] ],
	],
	'meta'     => [ 'template' => 'blank' ],
];
wp_update_post( [ 'ID' => $form_id, 'post_content' => wp_slash( wp_json_encode( $form_data, JSON_UNESCAPED_UNICODE ) ) ] );
$log( "form: $form_id" );

/* ---------------- Pages ---------------- */
function nova_page( $slug, $title, $content, $order ) {
	$p  = get_page_by_path( $slug );
	$id = wp_insert_post( [ 'ID' => $p ? $p->ID : 0, 'post_type' => 'page', 'post_status' => 'publish', 'post_name' => $slug, 'post_title' => $title, 'post_content' => $content, 'menu_order' => $order, 'comment_status' => 'closed' ] );
	foreach ( [ '_kad_post_title' => 'hide', '_kad_post_layout' => 'fullwidth', '_kad_post_content_style' => 'unboxed', '_kad_post_vertical_padding' => 'hide' ] as $k => $v ) { update_post_meta( $id, $k, $v ); }
	return $id;
}

// 1) Home
$cards = '';
foreach ( $products as $pr ) {
	$cards .= b_g( b_p( $pr[0], 'nv-icon' ) . b_h( $pr[1], 3, 'nv-card-title' ) . b_p( $pr[2], 'nv-price' ), 'nv-cat-card' );
}
$home  = b_g( b_wrap( b_cols( [
	[ b_p( '⚡ متجر إلكتروني مصري للتقنية اليومية', 'nv-eyebrow' )
	. b_h( 'Nova Store – تكنولوجيا ذكية بسعر أقل <span class="nv-en">(Smart Technology for Less)</span>', 1, 'nv-hero-title' )
	. b_p( 'سماعات لاسلكية وساعات ذكية وشواحن سريعة وباور بانك وملحقات يومية مختارة بعناية للمتسوق المصري: جودة عملية مضمونة، أسعار واضحة بالجنيه المصري، وشحن سريع لكل المحافظات.', 'nv-hero-lead' )
	. b_btns( [ [ 'تصفح المنتجات', '/products-features/', 'nv-btn-primary' ], [ 'لماذا Nova Store‏؟', '/why-nova-store/', 'nv-btn-outline' ] ] )
	. b_p( '<span>🚚 شحن خلال 24 – 72 ساعة</span><span>💵 الدفع عند الاستلام</span><span>🛡️ ضمان 6 أشهر</span>', 'nv-hero-badges' ), '52%' ],
	[ b_img( $img['hero'], $src( 'hero' ), 'منتجات Nova Store التقنية', 'nv-hero-img' ), '48%' ],
], 'nv-hero-cols' ) ), 'nv-hero' );
$home .= b_g( b_wrap( b_p( 'تسوّق حسب الفئة', 'nv-kicker' ) . b_h( '5 فئات تقنية بأسعار حقيقية تناسب ميزانيتك', 2, 'nv-section-title' ) . b_g( $cards, 'nv-cat-grid' ) ), 'nv-section nv-cats' );
$home .= b_g( b_wrap( b_cols( [
	b_h( 'أسعار اقتصادية', 3 ) . b_p( 'من 150 ج.م وحتى 1,800 ج.م فقط لأفضل قيمة مقابل السعر.' ),
	b_h( 'جودة عملية مضمونة', 3 ) . b_p( 'منتجات مجرّبة مع ضمان 6 أشهر واستبدال خلال 14 يومًا.' ),
	b_h( 'شحن سريع داخل مصر', 3 ) . b_p( 'توصيل لجميع المحافظات مع الدفع عند الاستلام.' ),
	b_h( 'دعم قبل وبعد الشراء', 3 ) . b_p( 'فريق يرد على استفساراتك عبر واتساب والبريد الإلكتروني.' ),
], 'nv-usp' ) ), 'nv-section nv-usp-wrap' );
$home .= b_g( b_wrap( b_cols( [
	[ b_h( 'باقة الطالب وصلت! 🎓', 2, 'nv-cta-title' ) . b_p( 'سماعة لاسلكية + باور بانك + كابل شحن سريع بسعر خاص 1,390 ج.م بدلًا من 1,650 ج.م.', 'nv-cta-text' ), '68%' ],
	[ b_btns( [ [ 'شاهد العروض', '/offers-campaigns/', 'nv-btn-primary' ] ] ), '32%' ],
], 'nv-cta-cols' ) ), 'nv-cta' );
$ids['home'] = nova_page( 'home', 'الرئيسية', $home, 1 );

// 2) About
$about  = b_banner( 'من نحن', 'قصة Nova Store', 'متجر إلكتروني مصري يجمع التكنولوجيا الذكية والعملية بسعر مناسب في مكان واحد.' );
$about .= b_g( b_wrap( b_cols( [
	[ b_h( 'من نحن؟', 2, 'nv-section-title' )
	. b_p( 'انطلق Nova Store من القاهرة بفكرة بسيطة: أن يحصل كل مصري على إكسسوارات تقنية يومية موثوقة دون أن يدفع أكثر مما يجب. نختار منتجاتنا بعناية من موردين معتمدين، ونختبر كل فئة قبل عرضها في المتجر.' )
	. b_p( 'نخدم الطلاب والمستقلين والموظفين والأسر الذين يبحثون عن سماعات وساعات ذكية وشواحن وباور بانك تُعتمد عليها في يومهم.' )
	. b_g( b_p( '«تكنولوجيا ذكية وعملية بسعر مناسب في مكان واحد»', 'nv-quote-text' ), 'nv-quote' ), '55%' ],
	[ b_img( $img['catalog'], $src( 'catalog' ), 'منتجات Nova Store', 'nv-rounded' ), '45%' ],
] ) ), 'nv-section' );
$about .= b_g( b_wrap( b_cols( [
	b_g( b_p( '🎯', 'nv-icon' ) . b_h( 'مهمتنا في السوق المصري', 3 ) . b_p( 'جعل التقنية اليومية في متناول الجميع بأسعار عادلة وشحن سريع وخدمة صادقة.' ), 'nv-info-card' ),
	b_g( b_p( '👁️', 'nv-icon' ) . b_h( 'رؤيتنا', 3 ) . b_p( 'أن نصبح الوجهة الأولى في مصر لإكسسوارات التقنية الاقتصادية الموثوقة.' ), 'nv-info-card' ),
	b_g( b_p( '⭐', 'nv-icon' ) . b_h( 'ميزتنا التنافسية', 3 ) . b_p( 'تشكيلة يومية متكاملة + ضمان واضح + أسعار بالجنيه المصري تبدأ من 150 ج.م.' ), 'nv-info-card' ),
] ) ), 'nv-section nv-soft' );
$ids['about'] = nova_page( 'about-us', 'من نحن', $about, 2 );

// 3) Products & Features
$pcards = '';
foreach ( $products as $pr ) {
	$pcards .= b_g(
		b_p( $pr[0], 'nv-icon' ) . b_h( $pr[1], 3, 'nv-card-title' ) . b_p( $pr[2], 'nv-price' ) . b_p( $pr[3], 'nv-card-text' ) . b_p( '✔ ' . $pr[4], 'nv-warranty' )
		. b_btns( [ [ 'اطلب الآن', '/contact-order/', 'nv-btn-primary nv-btn-sm' ] ] ),
		'nv-prod-card'
	);
}
$prod  = b_g( b_wrap( b_cols( [
	[ b_p( 'كتالوج Nova Store', 'nv-eyebrow' ) . b_h( 'منتجاتنا ومميزاتنا', 1, 'nv-banner-title' ) . b_p( '5 خطوط منتجات تقنية يومية بأسعار استرشادية واضحة من 150 إلى 1,800 ج.م، مع ضمان حقيقي وقيمة ممتازة مقابل السعر.', 'nv-banner-sub' ), '50%' ],
	[ b_img( $img['catalog'], $src( 'catalog' ), 'كتالوج منتجات Nova Store', 'nv-rounded' ), '50%' ],
], 'nv-hero-cols' ) ), 'nv-banner nv-banner-split' );
$prod .= b_g( b_wrap( b_p( 'خطوط المنتجات', 'nv-kicker' ) . b_h( 'اختر فئتك واطلب مباشرة', 2, 'nv-section-title' ) . b_g( $pcards, 'nv-prod-grid' ) ), 'nv-section' );
$prod .= b_g( b_wrap( b_cols( [
	b_g( b_p( '🛡️', 'nv-icon' ) . b_h( 'ضمان وموثوقية', 3 ) . b_p( 'ضمان 6 أشهر ضد عيوب الصناعة على السماعات والساعات والباور بانك.' ), 'nv-info-card' ),
	b_g( b_p( '💰', 'nv-icon' ) . b_h( 'قيمة مقابل السعر', 3 ) . b_p( 'أسعار أقل من المتاجر الكبرى بنفس الجودة العملية التي تحتاجها.' ), 'nv-info-card' ),
	b_g( b_p( '🔁', 'nv-icon' ) . b_h( 'استبدال سهل', 3 ) . b_p( 'استبدال أو استرجاع خلال 14 يومًا دون تعقيد.' ), 'nv-info-card' ),
	b_g( b_p( '🚚', 'nv-icon' ) . b_h( 'شحن لكل مصر', 3 ) . b_p( 'توصيل خلال 24 – 72 ساعة مع الدفع عند الاستلام.' ), 'nv-info-card' ),
] ) ), 'nv-section nv-soft' );
$ids['products'] = nova_page( 'products-features', 'منتجاتنا ومميزاتنا', $prod, 3 );

// 4) Why Nova
$why  = b_banner( 'مقارنة القيمة', 'لماذا Nova Store‏؟', 'مقارنة واضحة توضح لماذا يربح Nova Store في القيمة مقابل السعر أمام Tech Zone وSmart Hub وGadget Plus.' );
$why .= b_g( b_wrap( b_cols( [
	b_g( b_p( '💸', 'nv-icon' ) . b_h( 'الأسعار الاقتصادية', 3 ) . b_p( 'نطاق أسعار من 150 إلى 1,800 ج.م يناسب الطالب والموظف.' ), 'nv-info-card nv-accent' ),
	b_g( b_p( '✅', 'nv-icon' ) . b_h( 'الجودة العملية', 3 ) . b_p( 'منتجات مختبرة تؤدي المطلوب يوميًا مع ضمان 6 أشهر.' ), 'nv-info-card nv-accent' ),
	b_g( b_p( '🧰', 'nv-icon' ) . b_h( 'تنوع الإكسسوارات اليومية', 3 ) . b_p( '5 فئات متكاملة تغطي كل احتياجاتك التقنية في مكان واحد.' ), 'nv-info-card nv-accent' ),
	b_g( b_p( '🛒', 'nv-icon' ) . b_h( 'تجربة شراء سهلة ومباشرة', 3 ) . b_p( 'نموذج طلب بسيط ودفع عند الاستلام وتأكيد خلال 24 ساعة.' ), 'nv-info-card nv-accent' ),
] ) ), 'nv-section' );
$why .= b_g( b_wrap( b_h( 'Nova Store مقابل المنافسين', 2, 'nv-section-title' ) . b_table(
	[ 'معيار المقارنة', '<strong>Nova Store</strong>', 'Tech Zone', 'Smart Hub', 'Gadget Plus' ],
	[
		[ 'الأسعار', '<mark class="nv-win">اقتصادية: 150 – 1,800 ج.م</mark>', 'مرتفعة', 'متوسطة إلى مرتفعة', 'متوسطة' ],
		[ 'الجودة', '<mark class="nv-win">عملية مضمونة + ضمان 6 أشهر</mark>', 'عالية (علامات عالمية)', 'جيدة', 'متفاوتة' ],
		[ 'تنوع الإكسسوارات اليومية', '<mark class="nv-win">5 فئات يومية متكاملة</mark>', 'تركيز على الأجهزة الكبيرة', 'أجهزة منزل ذكي', 'ملحقات ألعاب' ],
		[ 'تجربة الشراء', '<mark class="nv-win">سهلة ومباشرة + دفع عند الاستلام</mark>', 'خطوات متعددة', 'متوسطة', 'متوسطة' ],
		[ 'العروض', '<mark class="nv-win">باقات طلاب ومستقلين + عروض موسمية</mark>', 'خصومات موسمية', 'محدودة', 'عروض ألعاب' ],
		[ 'التسويق الرقمي', '<mark class="nv-win">فيديوهات YouTube قصيرة 15 ثانية</mark>', 'إعلانات بحث', 'Facebook', 'Instagram' ],
	],
	'nv-compare'
) ), 'nv-section nv-soft' );
$why .= b_g( b_wrap( b_cols( [
	[ b_h( 'جاهز تجرّب الفرق؟', 2, 'nv-cta-title' ) . b_p( 'تصفح الكتالوج واطلب منتجك المفضل خلال دقيقة واحدة.', 'nv-cta-text' ), '68%' ],
	[ b_btns( [ [ 'تصفح المنتجات', '/products-features/', 'nv-btn-primary' ] ] ), '32%' ],
], 'nv-cta-cols' ) ), 'nv-cta' );
$ids['why'] = nova_page( 'why-nova-store', 'لماذا Nova Store‏؟', $why, 4 );

// 5) Offers & Campaigns
$bundle = function ( $tag, $title, $items, $old, $new, $cls = '' ) {
	return b_g( b_p( $tag, 'nv-tag' ) . b_h( $title, 3, 'nv-card-title' ) . b_list( $items, 'nv-checks' ) . b_p( '<s>' . $old . '</s> <strong>' . $new . '</strong>', 'nv-bundle-price' ) . b_btns( [ [ 'اطلب الباقة', '/contact-order/', 'nv-btn-primary nv-btn-sm' ] ] ), 'nv-bundle ' . $cls );
};
$off  = b_banner( 'العروض والحملات', 'عروض Nova Store الحالية', 'باقات مخصصة للطلاب والمستقلين، عروض موسمية على التقنية، وفيديوهات منتجات قصيرة 15 ثانية على YouTube وReels.' );
$off .= b_g( b_wrap( b_p( 'الباقات', 'nv-kicker' ) . b_h( 'باقات توفير جاهزة', 2, 'nv-section-title' ) . b_cols( [
	$bundle( '🎓 الأكثر طلبًا', 'باقة الطالب', [ 'سماعة لاسلكية', 'باور بانك 10,000 mAh', 'كابل شحن سريع USB-C' ], '1,650 ج.م', '1,390 ج.م', 'nv-featured' ),
	$bundle( '💻 للعمل الحر', 'باقة المستقل (Freelancer)', [ 'ساعة ذكية', 'شاحن سريع GaN 65W', 'حامل لابتوب قابل للطي' ], '2,450 ج.م', '2,090 ج.م' ),
	$bundle( '🎁 عرض موسمي', 'عروض نوفمبر وديسمبر', [ 'خصم حتى 20% على الشواحن', 'هدية كابل مع كل باور بانك', 'شحن مجاني فوق 1,000 ج.م' ], 'من 7 نوفمبر', 'حتى 7 ديسمبر 2026' ),
] ) ), 'nv-section' );
$vid = function ( $k, $title, $desc ) use ( $img, $src ) {
	return b_g( b_img( $img[ $k ], $src( $k, 'medium_large' ), $title, 'nv-video-thumb' ) . b_p( '▶ 0:15', 'nv-play' ) . b_h( $title, 3, 'nv-card-title' ) . b_p( $desc, 'nv-card-text' ), 'nv-video' );
};
$off .= b_g( b_wrap( b_p( 'YouTube &amp; Reels', 'nv-kicker' ) . b_h( 'عروض منتجات في 15 ثانية فقط', 2, 'nv-section-title' ) . b_p( 'نعرض كل منتج في فيديو قصير 15 ثانية على YouTube Shorts وInstagram Reels بتكرار منضبط 5 مرات أسبوعيًا لتجنب التشبع الإعلاني.', 'nv-section-lead' ) . b_cols( [
	$vid( 'hero', 'سماعات + ساعة في 15 ثانية', 'جولة سريعة على أهم مميزات السماعة والساعة الذكية.' ),
	$vid( 'catalog', 'باقة الطالب كاملة', 'كل ما يحتاجه الطالب في باقة واحدة بسعر خاص.' ),
	$vid( 'blog', 'يوم عمل مع Nova Store', 'كيف تساعد الإكسسوارات الذكية المستقل في يومه.' ),
] ) . b_btns( [ [ 'شاهد قناتنا على YouTube', 'https://www.youtube.com/@novastore.eg', 'nv-btn-outline-dark' ] ] ) ), 'nv-section nv-dark' );
$ids['offers'] = nova_page( 'offers-campaigns', 'العروض والحملات', $off, 5 );

// 6) Blog (posts page)
$p = get_page_by_path( 'blog' );
$ids['blog'] = wp_insert_post( [ 'ID' => $p ? $p->ID : 0, 'post_type' => 'page', 'post_status' => 'publish', 'post_name' => 'blog', 'post_title' => 'المدونة', 'post_content' => '', 'menu_order' => 6 ] );

// 7) Contact / Order
$contact  = b_banner( 'اطلب وتواصل معنا', 'اطلب منتجك أو أرسل استفسارك', 'املأ النموذج وسيتواصل معك فريق Nova Store خلال 24 ساعة لتأكيد الطلب والشحن.' );
$contact .= b_g( b_wrap( b_cols( [
	[ b_g( b_h( 'نموذج الطلب والاستفسار', 2, 'nv-form-title' ) . b_sc( '[wpforms id="' . $form_id . '" title="false"]' ), 'nv-form-card' ), '60%' ],
	[ b_g( b_h( '🚚 الشحن داخل مصر', 3 ) . b_list( [ 'القاهرة والجيزة: خلال 24 – 48 ساعة', 'باقي المحافظات: خلال 48 – 72 ساعة', 'الدفع عند الاستلام أو InstaPay / فودافون كاش', 'شحن مجاني للطلبات فوق 1,000 ج.م' ], 'nv-checks' ), 'nv-info-card' )
	. b_g( b_h( '🎧 الدعم الفني', 3 ) . b_list( [ 'البريد: <a href="mailto:support@novastore.eg">support@novastore.eg</a>', 'مواعيد العمل: يوميًا 10 ص – 10 م', 'استبدال خلال 14 يومًا + ضمان 6 أشهر' ], 'nv-checks' ), 'nv-info-card' )
	. b_g( b_h( '📱 تابعنا', 3 ) . b_p( '<a class="nv-social yt" href="https://www.youtube.com/@novastore.eg">YouTube</a><a class="nv-social ig" href="https://www.instagram.com/novastore.eg">Instagram</a><a class="nv-social fb" href="https://www.facebook.com/novastore.eg">Facebook</a><a class="nv-social tt" href="https://www.tiktok.com/@novastore.eg">TikTok</a>', 'nv-socials' ), 'nv-info-card' ), '40%' ],
] ) ), 'nv-section nv-soft' );
$ids['contact'] = nova_page( 'contact-order', 'اطلب وتواصل معنا', $contact, 7 );
$log( 'pages: ' . json_encode( $ids ) );

update_option( 'show_on_front', 'page' );
update_option( 'page_on_front', $ids['home'] );
update_option( 'page_for_posts', $ids['blog'] );

/* Remove WP sample content */
foreach ( get_posts( [ 'post_type' => 'post', 'post_status' => 'any', 'posts_per_page' => 20 ] ) as $sp ) {
	if ( $sp->post_name !== 'smart-accessories-buying-guide-egypt' ) { wp_delete_post( $sp->ID, true ); }
}
foreach ( [ 'hello-world' => 'post', 'sample-page' => 'page' ] as $slug => $type ) {
	$x = get_page_by_path( $slug, OBJECT, $type ); if ( $x ) { wp_delete_post( $x->ID, true ); }
}
foreach ( get_pages( [ 'post_status' => 'draft' ] ) as $d ) { wp_delete_post( $d->ID, true ); }

/* ---------------- Blog post ---------------- */
$cat = term_exists( 'دليل التقنية', 'category' );
if ( ! $cat ) { $cat = wp_insert_term( 'دليل التقنية', 'category', [ 'slug' => 'tech-guide' ] ); }
$cat_id = (int) ( is_array( $cat ) ? $cat['term_id'] : $cat );
$unc = get_term_by( 'slug', 'uncategorized', 'category' );
if ( $unc ) { wp_update_term( $unc->term_id, 'category', [ 'name' => 'غير مصنف' ] ); }
update_option( 'default_category', $cat_id );

$post_title = 'كيف تختار أفضل الإكسسوارات الذكية اليومية بسعر مناسب في مصر؟ دليل Nova Store';
$body  = b_p( 'سواء كنت طالبًا تتنقل بين المحاضرات، أو مستقلًا يعمل من المقهى، أو موظفًا مشغولًا طوال اليوم؛ الإكسسوارات الذكية الصحيحة توفر وقتك وتريحك — بشرط أن تختارها بذكاء ولا تدفع أكثر مما تستحق. في هذا الدليل العملي من <strong>Nova Store</strong> نشرح لك كيف تختار أفضل السماعات والساعات والشواحن والباور بانك بأسعار تتراوح بين <strong>150 – 1,800 ج.م</strong>.' );
$body .= b_h( '1. السماعات اللاسلكية: ركّز على البطارية والاتصال' );
$body .= b_p( 'ابحث عن إصدار Bluetooth 5.3 أو أحدث، وعمر بطارية لا يقل عن 5 ساعات للسماعة و20 ساعة مع العلبة، ومقاومة للعرق IPX4. للطالب يكفي موديل بعزل ضوضاء بسيط، أما المستقل فيحتاج ميكروفونًا واضحًا للمكالمات. نطاق السعر المناسب في Nova Store: <strong>450 – 1,200 ج.م</strong>.' );
$body .= b_h( '2. الساعات الذكية: اختر حسب استخدامك اليومي' );
$body .= b_p( 'إذا كان هدفك تنظيم يومك ومتابعة صحتك، فاهتم بدقة تتبع النوم والخطوات، وإشعارات الهاتف، وبطارية تدوم 5 – 7 أيام، وتوافقها مع Android وiPhone. الساعات الذكية لدينا تبدأ من <strong>650 ج.م</strong> وتصل إلى <strong>1,800 ج.م</strong>.' );
$body .= b_h( '3. الشواحن السريعة: القدرة والأمان أولًا' );
$body .= b_p( 'تأكد من دعم تقنية PD أو QC، وقدرة 20W على الأقل للهاتف و65W إذا كنت تشحن اللابتوب، ويفضّل شواحن GaN لأنها أصغر وأبرد. لا تشترِ شاحنًا بلا حماية من الحرارة والجهد الزائد. الأسعار: <strong>250 – 600 ج.م</strong>.' );
$body .= b_h( '4. الباور بانك: السعة المناسبة دون مبالغة' );
$body .= b_p( 'سعة 10,000 mAh تكفي لشحن الهاتف مرتين تقريبًا وهي مثالية للطالب، أما 20,000 mAh فمناسبة للسفر والعمل الميداني. اختر باور بانك بمنفذ USB-C ثنائي الاتجاه وشحن سريع. الأسعار: <strong>550 – 1,400 ج.م</strong>.' );
$body .= b_h( '5. الملحقات اليومية: تفاصيل صغيرة بفرق كبير' );
$body .= b_p( 'كابل شحن مقوّى، حامل هاتف للمكتب، وحافظة للسماعات؛ ملحقات بسيطة تطيل عمر أجهزتك وتريحك يوميًا بأسعار <strong>150 – 450 ج.م</strong>.' );
$body .= b_h( 'قائمة مراجعة سريعة قبل الشراء' );
$body .= b_list( [ 'حدد ميزانيتك والاستخدام الأساسي قبل التصفح.', 'تأكد من وجود ضمان واضح وسياسة استبدال.', 'قارن المواصفات الحقيقية وليس الشكل فقط.', 'اشترِ من متجر موثوق يوفر الدفع عند الاستلام.' ] );
$body .= b_p( 'في Nova Store جمعنا لك كل ذلك في مكان واحد: أسعار واضحة بالجنيه المصري، ضمان 6 أشهر، واستبدال خلال 14 يومًا، وشحن سريع لكل المحافظات.' );
$body .= b_p( '<strong>Nova Store – Smart Technology for Less.</strong>', 'nv-signoff' );
$ex = get_page_by_path( 'smart-accessories-buying-guide-egypt', OBJECT, 'post' );
$post_id = wp_insert_post( [
	'ID' => $ex ? $ex->ID : 0, 'post_type' => 'post', 'post_status' => 'publish', 'post_name' => 'smart-accessories-buying-guide-egypt',
	'post_title' => $post_title, 'post_content' => $body, 'post_category' => [ $cat_id ],
	'post_excerpt' => 'دليل عملي من Nova Store يساعد الطلاب والمستقلين والموظفين في مصر على اختيار السماعات والساعات الذكية والشواحن والباور بانك بسعر مناسب.',
	'post_date' => '2026-11-07 10:00:00',
] );
wp_set_post_categories( $post_id, [ $cat_id ] );
wp_set_post_tags( $post_id, [ 'سماعات لاسلكية', 'ساعات ذكية', 'باور بانك', 'شواحن سريعة', 'Nova Store' ] );
set_post_thumbnail( $post_id, $img['blog'] );
update_post_meta( $post_id, '_yoast_wpseo_focuskw', 'الإكسسوارات الذكية' );
update_post_meta( $post_id, '_yoast_wpseo_title', 'أفضل الإكسسوارات الذكية بسعر مناسب في مصر | دليل Nova Store' );
update_post_meta( $post_id, '_yoast_wpseo_metadesc', 'دليل Nova Store لاختيار الإكسسوارات الذكية في مصر: سماعات لاسلكية وساعات ذكية وشواحن سريعة وباور بانك بأسعار من 150 إلى 1,800 ج.م مع ضمان وشحن سريع.' );
update_post_meta( $post_id, '_yoast_wpseo_primary_category', $cat_id );
update_post_meta( $post_id, '_kad_post_layout', 'normal' );
$log( "post: $post_id cat: $cat_id" );

/* ---------------- Primary menu ---------------- */
$menu_name = 'القائمة الرئيسية';
$m = wp_get_nav_menu_object( $menu_name );
if ( $m ) { wp_delete_nav_menu( $m->term_id ); }
$menu_id = wp_create_nav_menu( $menu_name );
foreach ( [ 'home', 'about', 'products', 'why', 'offers', 'blog', 'contact' ] as $i => $k ) {
	wp_update_nav_menu_item( $menu_id, 0, [ 'menu-item-object-id' => $ids[ $k ], 'menu-item-object' => 'page', 'menu-item-type' => 'post_type', 'menu-item-status' => 'publish', 'menu-item-position' => $i + 1 ] );
}
set_theme_mod( 'nav_menu_locations', [ 'primary' => $menu_id, 'mobile' => $menu_id ] );
$log( "menu: $menu_id" );

/* ---------------- Kadence: global palette & typography ---------------- */
$pal = [ '#1D4ED8', '#F97316', '#0F172A', '#1E293B', '#475569', '#64748B', '#EFF6FF', '#F8FAFC', '#FFFFFF' ];
$names = [ 'Royal Electric Blue', 'Sunset Orange', 'Midnight Navy', 'Navy Text', 'Slate Text', 'Muted Slate', 'Ice Blue', 'Ice Gray', 'Pure White' ];
$arr = [];
foreach ( $pal as $i => $c ) { $arr[] = [ 'color' => $c, 'slug' => 'palette' . ( $i + 1 ), 'name' => $names[ $i ] ]; }
foreach ( [ [ '#FFFFFF', 'palette10', 'Palette Color Complement' ], [ '#13612e', 'palette11', 'Palette Color Success' ], [ '#1159af', 'palette12', 'Palette Color Info' ], [ '#b82105', 'palette13', 'Palette Color Alert' ], [ '#F97316', 'palette14', 'Palette Color Warning' ], [ '#f5a524', 'palette15', 'Palette Color Rating' ] ] as $x ) { $arr[] = [ 'color' => $x[0], 'slug' => $x[1], 'name' => $x[2] ]; }
update_option( 'kadence_global_palette', wp_json_encode( [ 'palette' => $arr, 'second-palette' => $arr, 'third-palette' => $arr, 'active' => 'palette' ] ) );

$font = 'IBM Plex Sans Arabic';
set_theme_mod( 'base_font', [ 'size' => [ 'desktop' => 17 ], 'lineHeight' => [ 'desktop' => 1.8 ], 'family' => $font, 'google' => true, 'weight' => '400', 'variant' => 'regular', 'color' => 'palette4' ] );
set_theme_mod( 'heading_font', [ 'family' => $font, 'google' => true, 'weight' => '700', 'variant' => '700' ] );
set_theme_mod( 'google_subsets', [ 'arabic' => true, 'latin' => true ] );
set_theme_mod( 'site_background', [ 'desktop' => [ 'color' => 'palette8' ] ] );
set_theme_mod( 'content_background', [ 'desktop' => [ 'color' => 'palette9' ] ] );
set_theme_mod( 'buttons_background', [ 'color' => 'palette1', 'hover' => 'palette2' ] );
set_theme_mod( 'link_color', [ 'highlight' => 'palette1', 'highlight-alt' => 'palette2', 'highlight-alt2' => 'palette9', 'style' => 'standard' ] );

/* ---------------- Kadence Header Builder ---------------- */
set_theme_mod( 'header_desktop_items', [
	'top'    => [ 'top_left' => [ 'html' ], 'top_left_center' => [], 'top_center' => [], 'top_right_center' => [], 'top_right' => [ 'social' ] ],
	'main'   => [ 'main_left' => [ 'logo' ], 'main_left_center' => [], 'main_center' => [ 'navigation' ], 'main_right_center' => [], 'main_right' => [ 'button' ] ],
	'bottom' => [ 'bottom_left' => [], 'bottom_left_center' => [], 'bottom_center' => [], 'bottom_right_center' => [], 'bottom_right' => [] ],
] );
set_theme_mod( 'header_mobile_items', [
	'popup'  => [ 'popup_content' => [ 'mobile-navigation' ] ],
	'top'    => [ 'top_left' => [], 'top_center' => [], 'top_right' => [] ],
	'main'   => [ 'main_left' => [ 'mobile-logo' ], 'main_center' => [], 'main_right' => [ 'popup-toggle' ] ],
	'bottom' => [ 'bottom_left' => [], 'bottom_center' => [], 'bottom_right' => [] ],
] );
set_theme_mod( 'header_top_background', [ 'desktop' => [ 'color' => '#0F172A' ] ] );
set_theme_mod( 'header_top_height', [ 'size' => [ 'mobile' => '', 'tablet' => '', 'desktop' => 40 ], 'unit' => [ 'mobile' => 'px', 'tablet' => 'px', 'desktop' => 'px' ] ] );
set_theme_mod( 'header_html_content', '🚚 شحن سريع لجميع محافظات مصر — الدفع عند الاستلام — ضمان 6 أشهر' );
set_theme_mod( 'header_html_typography', [ 'size' => [ 'desktop' => 14 ], 'lineHeight' => [ 'desktop' => '' ], 'family' => 'inherit', 'google' => false, 'weight' => '500', 'variant' => '500', 'color' => '#E2E8F0' ] );
set_theme_mod( 'header_social_items', [ 'items' => [
	[ 'id' => 'youtube', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'youtube', 'label' => 'YouTube' ],
	[ 'id' => 'instagram', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'instagramAlt', 'label' => 'Instagram' ],
	[ 'id' => 'facebook', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'facebook', 'label' => 'Facebook' ],
	[ 'id' => 'tiktok', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'tiktok', 'label' => 'TikTok' ],
] ] );
set_theme_mod( 'header_social_style', 'outline' );
set_theme_mod( 'header_social_icon_size', [ 'size' => 14, 'unit' => 'px' ] );
set_theme_mod( 'header_social_color', [ 'color' => '#E2E8F0', 'hover' => '#F97316' ] );
set_theme_mod( 'header_social_border_colors', [ 'color' => '#334155', 'hover' => '#F97316' ] );
set_theme_mod( 'header_main_background', [ 'desktop' => [ 'color' => '#FFFFFF' ] ] );
set_theme_mod( 'header_main_height', [ 'size' => [ 'mobile' => '', 'tablet' => '', 'desktop' => 84 ], 'unit' => [ 'mobile' => 'px', 'tablet' => 'px', 'desktop' => 'px' ] ] );
set_theme_mod( 'header_main_bottom_border', [ 'desktop' => [ 'width' => 1, 'unit' => 'px', 'style' => 'solid', 'color' => '#E2E8F0' ] ] );
set_theme_mod( 'logo_width', [ 'size' => [ 'mobile' => 38, 'tablet' => 42, 'desktop' => 46 ], 'unit' => [ 'mobile' => 'px', 'tablet' => 'px', 'desktop' => 'px' ] ] );
set_theme_mod( 'logo_layout', [ 'include' => [ 'mobile' => 'logo_title', 'tablet' => 'logo_title', 'desktop' => 'logo_title' ], 'layout' => [ 'mobile' => 'standard', 'tablet' => 'standard', 'desktop' => 'standard' ] ] );
set_theme_mod( 'brand_typography', [ 'size' => [ 'desktop' => 24 ], 'lineHeight' => [ 'desktop' => 1.2 ], 'family' => 'inherit', 'google' => false, 'weight' => '700', 'variant' => '700', 'color' => 'palette3' ] );
set_theme_mod( 'primary_navigation_color', [ 'color' => 'palette3', 'hover' => 'palette1', 'active' => 'palette1' ] );
set_theme_mod( 'primary_navigation_typography', [ 'size' => [ 'desktop' => 15 ], 'lineHeight' => [ 'desktop' => '' ], 'family' => 'inherit', 'google' => false, 'weight' => '600', 'variant' => '600' ] );
set_theme_mod( 'primary_navigation_spacing', [ 'size' => 1.0, 'unit' => 'em' ] );
set_theme_mod( 'primary_navigation_style', 'underline' );
set_theme_mod( 'header_button_label', 'تسوق الآن' );
set_theme_mod( 'header_button_link', '/products-features/' );
set_theme_mod( 'header_button_style', 'filled' );
set_theme_mod( 'header_button_size', 'medium' );
set_theme_mod( 'header_button_color', [ 'color' => '#FFFFFF', 'hover' => '#FFFFFF' ] );
set_theme_mod( 'header_button_background', [ 'color' => '#F97316', 'hover' => '#EA580C' ] );
set_theme_mod( 'header_button_border_colors', [ 'color' => '#F97316', 'hover' => '#EA580C' ] );
set_theme_mod( 'header_button_radius', [ 'size' => [ 999, 999, 999, 999 ], 'unit' => 'px', 'locked' => true ] );
set_theme_mod( 'header_button_typography', [ 'size' => [ 'desktop' => 15 ], 'lineHeight' => [ 'desktop' => '' ], 'family' => 'inherit', 'google' => false, 'weight' => '700', 'variant' => '700' ] );
set_theme_mod( 'header_sticky', 'main' );
set_theme_mod( 'mobile_trigger_color', [ 'color' => 'palette3', 'hover' => 'palette1' ] );

/* ---------------- Social links (shared by header/footer) ---------------- */
set_theme_mod( 'youtube_link', 'https://www.youtube.com/@novastore.eg' );
set_theme_mod( 'instagram_link', 'https://www.instagram.com/novastore.eg' );
set_theme_mod( 'facebook_link', 'https://www.facebook.com/novastore.eg' );
set_theme_mod( 'tiktok_link', 'https://www.tiktok.com/@novastore.eg' );
set_theme_mod( 'social_links_open_new_tab', true );

/* ---------------- Kadence Footer Builder ---------------- */
set_theme_mod( 'footer_items', [
	'top'    => [ 'top_1' => [], 'top_2' => [], 'top_3' => [], 'top_4' => [], 'top_5' => [] ],
	'middle' => [ 'middle_1' => [ 'footer-widget1' ], 'middle_2' => [ 'footer-widget2' ], 'middle_3' => [ 'footer-widget3', 'footer-social' ], 'middle_4' => [], 'middle_5' => [] ],
	'bottom' => [ 'bottom_1' => [ 'footer-html' ], 'bottom_2' => [], 'bottom_3' => [], 'bottom_4' => [], 'bottom_5' => [] ],
] );
set_theme_mod( 'footer_middle_columns', '3' );
set_theme_mod( 'footer_middle_layout', [ 'mobile' => 'row', 'tablet' => '', 'desktop' => 'left-golden' ] );
set_theme_mod( 'footer_middle_background', [ 'desktop' => [ 'color' => '#0F172A' ] ] );
set_theme_mod( 'footer_middle_top_spacing', [ 'size' => [ 'mobile' => '', 'tablet' => '', 'desktop' => 56 ], 'unit' => [ 'mobile' => 'px', 'tablet' => 'px', 'desktop' => 'px' ] ] );
set_theme_mod( 'footer_middle_bottom_spacing', [ 'size' => [ 'mobile' => '', 'tablet' => '', 'desktop' => 40 ], 'unit' => [ 'mobile' => 'px', 'tablet' => 'px', 'desktop' => 'px' ] ] );
set_theme_mod( 'footer_middle_widget_title', [ 'size' => [ 'desktop' => 18 ], 'lineHeight' => [ 'desktop' => '' ], 'family' => 'inherit', 'google' => false, 'weight' => '700', 'variant' => '700', 'color' => '#FFFFFF' ] );
set_theme_mod( 'footer_middle_widget_content', [ 'size' => [ 'desktop' => 15 ], 'lineHeight' => [ 'desktop' => 1.9 ], 'family' => 'inherit', 'google' => false, 'weight' => '', 'variant' => '', 'color' => '#CBD5E1' ] );
set_theme_mod( 'footer_middle_widget_content_color', [ 'color' => '#CBD5E1', 'hover' => '#F97316' ] );
set_theme_mod( 'footer_bottom_background', [ 'desktop' => [ 'color' => '#0B1120' ] ] );
set_theme_mod( 'footer_bottom_top_border', [ 'desktop' => [ 'width' => 3, 'unit' => 'px', 'style' => 'solid', 'color' => '#F97316' ] ] );
set_theme_mod( 'footer_html_content', '© 2026 Nova Store. All Rights Reserved.' );
set_theme_mod( 'footer_html_align', [ 'mobile' => '', 'tablet' => '', 'desktop' => 'center' ] );
set_theme_mod( 'footer_html_typography', [ 'size' => [ 'desktop' => 14 ], 'lineHeight' => [ 'desktop' => '' ], 'family' => 'inherit', 'google' => false, 'weight' => '500', 'variant' => '500', 'color' => '#94A3B8' ] );
set_theme_mod( 'footer_social_items', [ 'items' => [
	[ 'id' => 'youtube', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'youtube', 'label' => 'YouTube' ],
	[ 'id' => 'instagram', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'instagramAlt', 'label' => 'Instagram' ],
	[ 'id' => 'facebook', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'facebook', 'label' => 'Facebook' ],
	[ 'id' => 'tiktok', 'enabled' => true, 'source' => 'icon', 'url' => '', 'imageid' => '', 'width' => 24, 'icon' => 'tiktok', 'label' => 'TikTok' ],
] ] );
set_theme_mod( 'footer_social_style', 'filled' );
set_theme_mod( 'footer_social_show_label', false );
set_theme_mod( 'footer_social_icon_size', [ 'size' => 18, 'unit' => 'px' ] );
set_theme_mod( 'footer_social_color', [ 'color' => '#FFFFFF', 'hover' => '#FFFFFF' ] );
set_theme_mod( 'footer_social_background', [ 'color' => '#1D4ED8', 'hover' => '#F97316' ] );

/* Footer widgets */
$w = [];
$logo_url = $src( 'logo', 'medium' );
$w[2] = [ 'content' => "<!-- wp:image {\"id\":{$img['logo']},\"width\":\"64px\",\"sizeSlug\":\"medium\",\"linkDestination\":\"none\",\"className\":\"nv-foot-logo\"} -->\n<figure class=\"wp-block-image size-medium is-resized nv-foot-logo\"><img src=\"$logo_url\" alt=\"Nova Store\" class=\"wp-image-{$img['logo']}\" style=\"width:64px\"/></figure>\n<!-- /wp:image -->\n" . b_h( 'Nova Store', 3, 'nv-foot-brand' ) . b_p( 'تكنولوجيا ذكية وعملية بسعر مناسب في مكان واحد — شحن سريع داخل مصر', 'nv-foot-tagline' ) . b_p( '<span dir="ltr">Smart Technology for Less</span>', 'nv-foot-en' ) ];
$w[3] = [ 'content' => b_h( 'روابط المتجر', 3, 'nv-foot-title' ) . b_list( [
	'<a href="/products-features/">منتجاتنا ومميزاتنا</a>', '<a href="/why-nova-store/">لماذا Nova Store‏؟</a>', '<a href="/offers-campaigns/">العروض والحملات</a>', '<a href="/blog/">المدونة</a>', '<a href="/contact-order/">اطلب وتواصل معنا</a>',
], 'nv-foot-links' ) ];
$w[4] = [ 'content' => b_h( 'تواصل معنا', 3, 'nv-foot-title' ) . b_p( '✉️ <a href="mailto:support@novastore.eg">support@novastore.eg</a>', 'nv-foot-mail' ) . b_p( '📍 القاهرة، جمهورية مصر العربية', 'nv-foot-mail' ) . b_p( 'تابعنا على YouTube وInstagram وFacebook وTikTok', 'nv-foot-small' ) ];
$w['_multiwidget'] = 1;
update_option( 'widget_block', $w );
$sw = get_option( 'sidebars_widgets', [] );
$sw['footer1'] = [ 'block-2' ]; $sw['footer2'] = [ 'block-3' ]; $sw['footer3'] = [ 'block-4' ];
$sw['sidebar-primary'] = []; $sw['wp_inactive_widgets'] = [];
update_option( 'sidebars_widgets', $sw );

/* ---------------- Additional CSS ---------------- */
$css_path = rtrim( $nova_assets_dir, '/' ) . '/nova-style.css';
$css = file_exists( $css_path ) ? file_get_contents( $css_path ) : '';
if ( ! $css ) {
	$resp = wp_remote_get( $nova_raw_base . 'web-setup/nova-style.css' );
	if ( ! is_wp_error( $resp ) ) { $css = wp_remote_retrieve_body( $resp ); }
}
$r = wp_update_custom_css_post( $css, [ 'stylesheet' => 'kadence' ] );
if ( ! is_wp_error( $r ) ) { set_theme_mod( 'custom_css_post_id', $r->ID ); }

flush_rewrite_rules( true );
$log( 'DONE' );
