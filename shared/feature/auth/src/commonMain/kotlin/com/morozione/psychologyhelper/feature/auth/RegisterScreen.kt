package com.morozione.psychologyhelper.feature.auth

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import cafe.adriel.voyager.core.screen.Screen
import cafe.adriel.voyager.koin.koinScreenModel
import cafe.adriel.voyager.navigator.LocalNavigator
import cafe.adriel.voyager.navigator.currentOrThrow
import com.morozione.psychologyhelper.ui.component.PsychologyButton
import com.morozione.psychologyhelper.ui.component.PsychologyTextField
import com.morozione.psychologyhelper.ui.theme.Dimens
import com.morozione.psychologyhelper.feature.auth.resources.Res
import com.morozione.psychologyhelper.feature.auth.resources.auth_back
import com.morozione.psychologyhelper.feature.auth.resources.auth_email_label
import com.morozione.psychologyhelper.feature.auth.resources.auth_email_placeholder
import com.morozione.psychologyhelper.feature.auth.resources.auth_hide_password
import com.morozione.psychologyhelper.feature.auth.resources.auth_password_label
import com.morozione.psychologyhelper.feature.auth.resources.auth_show_password
import com.morozione.psychologyhelper.feature.auth.resources.register_display_name_label
import com.morozione.psychologyhelper.feature.auth.resources.register_display_name_placeholder
import com.morozione.psychologyhelper.feature.auth.resources.register_have_account_sign_in
import com.morozione.psychologyhelper.feature.auth.resources.register_heading
import com.morozione.psychologyhelper.feature.auth.resources.register_submit
import com.morozione.psychologyhelper.feature.auth.resources.register_subtitle
import com.morozione.psychologyhelper.feature.auth.resources.register_title
import org.jetbrains.compose.resources.stringResource

@OptIn(ExperimentalMaterial3Api::class)
class RegisterScreen : Screen {

    @Composable
    override fun Content() {
        val navigator = LocalNavigator.currentOrThrow
        val screenModel = koinScreenModel<RegisterScreenModel>()
        val state by screenModel.state.collectAsState()
        var passwordVisible by remember { mutableStateOf(false) }
        val snackbarHostState = remember { SnackbarHostState() }

        LaunchedEffect(Unit) {
            screenModel.effects.collect { effect ->
                when (effect) {
                    is RegisterEffect.ShowError -> snackbarHostState.showSnackbar(effect.message)
                }
            }
        }

        Scaffold(
            topBar = {
                TopAppBar(
                    title = { Text(stringResource(Res.string.register_title)) },
                    navigationIcon = {
                        IconButton(onClick = { navigator.pop() }) {
                            Icon(Icons.Filled.ArrowBack, contentDescription = stringResource(Res.string.auth_back))
                        }
                    }
                )
            },
            snackbarHost = { SnackbarHost(snackbarHostState) }
        ) { paddingValues ->
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Top,
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                        .imePadding()
                        .padding(horizontal = Dimens.spaceXxl, vertical = Dimens.spaceLg)
                ) {
                    Text(
                        text = stringResource(Res.string.register_heading),
                        style = MaterialTheme.typography.headlineSmall,
                        color = MaterialTheme.colorScheme.primary
                    )
                    Text(
                        text = stringResource(Res.string.register_subtitle),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onBackground.copy(alpha = 0.6f)
                    )
                    Spacer(Modifier.height(Dimens.space3xl))

                    PsychologyTextField(
                        value = state.displayName,
                        onValueChange = { screenModel.onIntent(RegisterIntent.UpdateDisplayName(it)) },
                        label = stringResource(Res.string.register_display_name_label),
                        placeholder = stringResource(Res.string.register_display_name_placeholder)
                    )
                    Spacer(Modifier.height(Dimens.spaceLg))

                    PsychologyTextField(
                        value = state.email,
                        onValueChange = { screenModel.onIntent(RegisterIntent.UpdateEmail(it)) },
                        label = stringResource(Res.string.auth_email_label),
                        placeholder = stringResource(Res.string.auth_email_placeholder),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email)
                    )
                    Spacer(Modifier.height(Dimens.spaceLg))

                    PsychologyTextField(
                        value = state.password,
                        onValueChange = { screenModel.onIntent(RegisterIntent.UpdatePassword(it)) },
                        label = stringResource(Res.string.auth_password_label),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                        visualTransformation = if (passwordVisible) VisualTransformation.None
                        else PasswordVisualTransformation(),
                        trailingIcon = {
                            IconButton(onClick = { passwordVisible = !passwordVisible }) {
                                Icon(
                                    imageVector = if (passwordVisible) Icons.Filled.Visibility
                                    else Icons.Filled.VisibilityOff,
                                    contentDescription = if (passwordVisible) stringResource(Res.string.auth_hide_password) else stringResource(Res.string.auth_show_password)
                                )
                            }
                        }
                    )
                    Spacer(Modifier.height(Dimens.spaceXxl))

                    PsychologyButton(
                        text = stringResource(Res.string.register_submit),
                        onClick = { screenModel.onIntent(RegisterIntent.Submit) },
                        isLoading = state.isLoading
                    )
                    Spacer(Modifier.height(Dimens.spaceMd))

                    TextButton(
                        onClick = { navigator.pop() },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text(
                            text = stringResource(Res.string.register_have_account_sign_in),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                }
            }
        }
    }
}
