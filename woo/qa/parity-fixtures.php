<?php
/** Idempotent, disposable localhost parity data; never production catalogue material. */
if (!defined('WP_CLI') || !WP_CLI || 'http://localhost:18080' !== untrailingslashit(home_url())) {
    throw new RuntimeException('Parity fixtures are restricted to the disposable localhost store.');
}
update_option('blogname', 'Solidmint');
update_option('blogdescription', 'Disposable local QA store — dummy catalogue');
update_option('blog_public', 0);
$categories = [
    'devotional-and-heritage'=>'Devotional & heritage',
    'games-and-collectibles'=>'Games & collectibles',
    'for-the-home'=>'For the home',
    'for-the-desk-and-shelf'=>'For the desk & shelf',
];
$ids = [];
foreach ($categories as $slug=>$name) {
    $term = get_term_by('slug', $slug, 'product_cat');
    $ids[$slug] = $term ? $term->term_id : wp_insert_term($name, 'product_cat', ['slug'=>$slug, 'description'=>'DUMMY QA department. Not a live assortment.'])['term_id'];
}
$products = [
    ['DEVOTIONAL','DUMMY Modern Shrine Study','devotional-and-heritage','3499',[229,198,147]],
    ['CHESS','DUMMY Court Chess Display','games-and-collectibles','6999',[181,189,151]],
    ['ROBOT','DUMMY Totem Collector Study','games-and-collectibles','4299',[184,160,143]],
    ['HOME','DUMMY Home Vessel Study','for-the-home','2199',[166,184,178]],
    ['DESK','DUMMY Desktop Organiser Study','for-the-desk-and-shelf','1899',[195,167,153]],
    ['HERITAGE','DUMMY Heritage Arch Study','devotional-and-heritage','5499',[198,173,125]],
    ['GAME','DUMMY Puzzle Display Study','games-and-collectibles','2999',[158,180,195]],
    ['SHELF','DUMMY Shelf Sculpture Study','for-the-desk-and-shelf','2499',[178,162,188]],
];
foreach ($products as $i=>$row) {
    [$key,$name,$category,$price,$rgb] = $row;
    $sku = 'PARITY-QA-'.$key;
    $id = wc_get_product_id_by_sku($sku);
    $p = $id ? wc_get_product($id) : new WC_Product_Simple();
    $p->set_name($name); $p->set_slug('dummy-'.strtolower($key).'-study'); $p->set_sku($sku);
    $p->set_status('publish'); $p->set_catalog_visibility('visible'); $p->set_regular_price($price);
    $p->set_description('<p>DUMMY LOCAL QA FIXTURE. This is a geometric display placeholder used to test the storefront. It is not an approved product, offer, sculpt, licensed item or shipping promise.</p>');
    $p->set_short_description('DUMMY QA fixture · polymer placeholder · not for sale');
    $p->set_category_ids([$ids[$category]]); $p->set_stock_status('instock'); $p->set_virtual(false);
    $p->set_date_created(time() - 600 - $i * 60);
    $p->save();
    if (!$p->get_image_id()) {
        $im = imagecreatetruecolor(800,800);
        $bg = imagecolorallocate($im,247,244,236); imagefill($im,0,0,$bg);
        $color = imagecolorallocate($im,...$rgb); $ink = imagecolorallocate($im,43,49,45);
        imagefilledrectangle($im,220,260,580,620,$color);
        imagefilledellipse($im,400,260,360,180,$color);
        imagestring($im,5,275,690,'DUMMY QA - '.$key,$ink);
        ob_start(); imagepng($im); $bytes = ob_get_clean(); imagedestroy($im);
        $upload = wp_upload_bits('parity-qa-'.strtolower($key).'.png',null,$bytes);
        if ($upload['error']) throw new RuntimeException($upload['error']);
        $attachment = wp_insert_attachment(['post_mime_type'=>'image/png','post_title'=>'DUMMY QA '.$key,'post_status'=>'inherit'],$upload['file'],$p->get_id());
        require_once ABSPATH.'wp-admin/includes/image.php';
        wp_update_attachment_metadata($attachment,wp_generate_attachment_metadata($attachment,$upload['file']));
        update_post_meta($attachment,'_wp_attachment_image_alt','DUMMY geometric QA placeholder for '.$key);
        $p->set_image_id($attachment); $p->save();
    }
}
$pages = require __DIR__ . '/store-page-fixtures.php';
$home=get_page_by_path('home');
if ($home) { wp_update_post(['ID'=>$home->ID,'post_content'=>'']); update_option('show_on_front','page'); update_option('page_on_front',$home->ID); }
flush_rewrite_rules();
echo wp_json_encode(['products'=>count($products),'curated_categories'=>$ids,'pages'=>count($pages),'scope'=>'DUMMY disposable localhost only'],JSON_PRETTY_PRINT)."\n";
