<?php
/** WordPress discussion template. */
defined( 'ABSPATH' ) || exit;
if ( post_password_required() ) { return; }
?>
<section class="shop-comments">
	<?php if ( have_comments() ) : ?>
		<h2><?php esc_html_e( 'Comments', 'solidmint' ); ?></h2>
		<ol><?php wp_list_comments( array( 'style' => 'ol', 'short_ping' => true ) ); ?></ol>
		<?php the_comments_pagination(); ?>
	<?php endif; ?>
	<?php comment_form(); ?>
</section>
